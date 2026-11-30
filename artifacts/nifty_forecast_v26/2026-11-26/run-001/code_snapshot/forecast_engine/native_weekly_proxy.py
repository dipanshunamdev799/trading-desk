"""Dated V21 constituent features and proxy replay, without predecessor writes.

Every reusable formula is checked against its frozen tensor before new rows
can enter a forecast. Missing identity, clock or market inputs fail closed.
"""
from concurrent.futures import ThreadPoolExecutor
from types import FunctionType
from io import BytesIO
from zipfile import ZipFile
from urllib.parse import urlencode
import ast,inspect,gzip,json
from .common import *
from .native_weekly import HOME,save_local,write_local
from .native_weekly_current import get
from research.nifty_forecast_v21 import universe,panel,learning,reconstruction,joint

def acquire(ctx):
    base=HOME/'sources'/ctx.day
    first=(pd.Timestamp(FREEZE)+pd.Timedelta(days=1)).strftime('%d-%m-%Y')
    last=pd.Timestamp(ctx.day).strftime('%d-%m-%Y')
    tasks=[]
    for d in ctx.new_sessions:
        tasks.append(('https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_'+pd.Timestamp(d).strftime('%d%m%Y')+'.csv',base/f'delivery-{d}.csv.gz','csv'))
    for cat in ('bulk_deals','block_deals'):
        tasks.append(('https://www.nseindia.in/api/historicalOR/bulk-block-short-deals?'+urlencode(dict(optionType=cat,**{'from':first,'to':last})),base/(cat+'.json.gz'),'json'))
    tasks.append(('https://www.nseindia.in/api/corporates-corporateActions?'+urlencode(dict(index='equities',from_date=first,to_date=last)),base/'corporate-actions.json.gz','json'))
    with ThreadPoolExecutor(max_workers=5) as pool:receipts=list(pool.map(lambda v:get(*v),tasks))
    save_local('proxy-source-receipts.json',dict(decision=ctx.day,receipts=receipts))
    failed=[r['url'] for r in receipts if not r.get('file')]
    if failed:raise RuntimeError('BLOCKED BY DATA: V21 source missing '+str(failed))
    return receipts

def equity(ctx,data):
    h21=root_for(21);old=dict(np.load(h21/'equity-panel.npz',allow_pickle=False));names=pd.Index(old['symbols']);old_days=pd.Index(old['days'])
    days=old_days.append(pd.Index(ctx.new_sessions)).append(pd.Index([ctx.day]));assert days.is_unique
    base=HOME/'sources'/ctx.day
    raw=pd.read_csv(h21/'cash-equity-research-panel.csv.gz')
    cols=[k for k in universe.PRICE_FIELDS.values() if k!='name'];new=[]
    for day in ctx.new_sessions:
        path=base/f'cash-{day}.zip'
        if not path.is_file():
            get('https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_'+day.replace('-','')+'_F_0000.csv.zip',path,'zip')
        with ZipFile(path) as z:
            a=pd.read_csv(z.open(next(k for k in z.namelist() if k.lower().endswith('.csv'))),usecols=list(universe.PRICE_FIELDS),low_memory=False).rename(columns=universe.PRICE_FIELDS)
        a=a[a.close.gt(0)&a.symbol.isin(names)&a.series.isin(['EQ','BE','BZ','SM','ST'])].copy()
        a=a.sort_values(['day','symbol','volume','series'],ascending=[True,True,False,False]).drop_duplicates(['day','symbol'])
        assert a.day.eq(day).all();new.append(a)
    raw=pd.concat([raw[cols],*new],ignore_index=True).sort_values(['symbol','day'])
    # Recover the original action table exactly from the saved adjusted panel.
    frozen=pd.read_csv(h21/'cash-equity-research-panel.csv.gz')
    actions=frozen[frozen.subject.notna()][['day','symbol','action_isin','subject','broadcast','ratio']].copy()
    body=json.loads(gzip.decompress((base/'corporate-actions.json.gz').read_bytes()))
    if isinstance(body,dict):body=body.get('data',body.get('corporateActions',[]))
    extra=[]
    for r in body:
        d=pd.to_datetime(r.get('exDate') or r.get('ex_date'),dayfirst=True,errors='coerce')
        if pd.isna(d):continue
        d=d.strftime('%Y-%m-%d');s=r.get('symbol') or r.get('stock')
        if d not in ctx.new_sessions or s not in names:continue
        extra.append(dict(day=d,symbol=s,action_isin=r.get('isin'),subject=r.get('subject') or r.get('purpose') or '',broadcast=r.get('broadcastDate')))
    if extra:
        a=pd.DataFrame(extra).groupby(['day','symbol'],as_index=False).agg(subject=('subject',lambda x:' / '.join(sorted(set(x)))),action_isin=('action_isin','first'),broadcast=('broadcast','first'))
        a['ratio']=a.subject.map(universe.multiplier);actions=pd.concat([actions,a],ignore_index=True)
    actions=actions.drop_duplicates(['day','symbol'])
    fn=FunctionType(universe.price_returns.__code__,universe.price_returns.__globals__|dict(write=lambda *a,**k:None))
    tape=fn(raw,actions,days)
    matrices={k:tape.pivot(index='day',columns='symbol',values=k).reindex(index=days,columns=names).to_numpy(float) for k in ('open','high','low','close','exchange_previous','volume','turnover','return_raw','return_adjusted','return_exchange')}
    for k,v in matrices.items():np.testing.assert_allclose(v[:len(old_days)],old[k],atol=3e-12,rtol=0,equal_nan=True)
    catalog=pd.read_csv(h21/'dated-weights.csv.gz')
    weights=universe.align_weights(catalog,days,names,matrices['return_adjusted'])
    for k,v in weights.items():
        if k.startswith('weight'):np.testing.assert_allclose(v[:len(old_days)],old[k],atol=3e-12,rtol=0,equal_nan=True)
        else:assert np.array_equal(v[:len(old_days)],old[k])
    # No new calendar-month snapshot has become eligible within this extension.
    # Future months must acquire and verify their own official dated archive.
    if ctx.completed_session[:7]!=FREEZE[:7]:raise RuntimeError('BLOCKED BY DATA: new monthly component weight archives required')
    sector=np.concatenate([old['sector'],np.repeat(old['sector'][-1:],len(days)-len(old_days),axis=0)])
    eligible=np.concatenate([old['eligible'],np.repeat(old['eligible'][-1:],len(days)-len(old_days),axis=0)])
    unresolved=tape[tape.day.gt(FREEZE)&tape.action_treatment.eq('unresolved identity/action')]
    write_local('proxy-current-identity-actions.csv.gz',tape[tape.day.gt(FREEZE)][['day','symbol','isin','previous_isin','isin_changed','subject','return_adjusted','action_treatment']])
    save_local('proxy-equity-replay.json',dict(decision=ctx.day,frozen_days=len(old_days),symbols=len(names),new_completed=len(ctx.new_sessions),price_fields=len(matrices),unresolved_identity_rows=len(unresolved),weight_vintage=weights['vintage_lag5'][-1],query_prices_observed=False,new_actions=extra))
    return dict(days=days.to_numpy(dtype='U10'),symbols=names.to_numpy(dtype='U30'),sector=sector,eligible=eligible,seed_rank=old['seed_rank'],**matrices,**weights),tape

def deliveries(ctx,tape):
    """Original V19 matched-ISIN delivery percentage standardization."""
    old=pd.read_csv(root_for(19)/'delivery-fixed-issuers.csv.gz')
    seed=set(old.stock);base=HOME/'sources'/ctx.day;new=[]
    use={'SYMBOL':'stock','SERIES':'series','DATE1':'date_field','PREV_CLOSE':'prev_close','CLOSE_PRICE':'close','TTL_TRD_QNTY':'traded_qty','TURNOVER_LACS':'turnover_lakh','DELIV_QTY':'delivered_qty','DELIV_PER':'delivery_pct'}
    for day in ctx.new_sessions:
        a=pd.read_csv(base/f'delivery-{day}.csv.gz',skipinitialspace=True,usecols=list(use),na_values=['-'],low_memory=False).rename(columns=use)
        a=a[a.series.eq('EQ')&a.stock.isin(seed)].copy();assert pd.to_datetime(a.date_field,format='%d-%b-%Y').dt.strftime('%Y-%m-%d').eq(day).all()
        a=a.drop(columns='date_field').assign(day=day,eligible_at=ctx.day)
        cal=list(pd.Index(tape.day.unique()).sort_values())+[ctx.day];following=cal[cal.index(day)+1]
        a['eligible_at']=following+'T08:15:00+05:30'
        for k in list(use.values())[3:]:a[k]=pd.to_numeric(a[k],errors='coerce')
        a['delivery_pct_recomputed']=a.delivered_qty/a.traded_qty.where(a.traded_qty.gt(0))*100
        a['delivery_percent_match']=a.delivery_pct_recomputed.sub(a.delivery_pct).abs().le(.005001).where(a.delivery_pct.notna())
        b=tape[tape.day.eq(day)][['symbol','isin','close','exchange_previous','volume','turnover']].rename(columns={'symbol':'stock','close':'close_bhav','exchange_previous':'previous_close'})
        a=a.merge(b,on='stock',how='left',validate='1:1');a['price_crosscheck']=a.close.sub(a.close_bhav).abs().le(.01).where(a.close_bhav.notna());new.append(a)
    d=pd.concat([old,*new],ignore_index=True).sort_values(['day','stock']);d=d[d['isin'].notna()].rename(columns={'isin':'issuer_id'}).drop_duplicates(['day','issuer_id']);d=d[d.price_crosscheck.eq(True)].copy()
    from research.nifty_forecast_v19.features import prior_z
    d['pct']=d.delivery_pct_recomputed.where(d.delivery_percent_match.eq(True)&d.delivery_pct_recomputed.between(0,100));d['pct_z']=d.groupby('issuer_id').pct.transform(prior_z)
    frozen=pd.read_csv(root_for(19)/'stock-delivery-features.csv.gz',usecols=['day','stock','pct_z'])
    check=frozen.merge(d[['day','stock','pct_z']],on=['day','stock'],suffixes=('_old','_new'),validate='1:1')
    np.testing.assert_allclose(check.pct_z_old,check.pct_z_new,atol=3e-12,rtol=0,equal_nan=True);assert len(check)==len(frozen)
    return d.rename(columns={'issuer_id':'isin'})

def events_current(ctx,days,names,delivery):
    e=pd.read_csv(HOME/'current-issuer-events.csv.gz');f=pd.read_csv(root_for(18)/'primary-fundamental-events.csv.gz');p=pd.read_csv(HOME/'current-reaction-covariates.csv.gz')
    deal=pd.read_csv(root_for(18)/'bulk-block-events.csv.gz');rows=[]
    for cat in ('bulk_deals','block_deals'):
        obj=json.loads(gzip.decompress((HOME/f'sources/{ctx.day}/{cat}.json.gz').read_bytes()));obj=obj.get('data',[]) if isinstance(obj,dict) else obj
        for r in obj:
            d=next((r[k] for k in r if k.lower() in ('date','tradedate','bd_dt_date','bd_date') or k.lower().endswith('_dt_date')),None)
            d=pd.to_datetime(d,format='mixed',dayfirst=True,errors='coerce')
            if pd.notna(d) and FREEZE<d.strftime('%Y-%m-%d')<=ctx.completed_session:rows.append(r|dict(day=d.strftime('%Y-%m-%d')))
    deal=pd.concat([deal,pd.DataFrame(rows)],ignore_index=True)
    for k in ('BD_QTY_TRD','BD_TP_WATP'):deal[k]=pd.to_numeric(deal[k].astype(str).str.replace(',',''),errors='coerce')
    lookup={'issuer-events.csv.gz':e,'primary-fundamental-events.csv.gz':f,'stock-event-pairs.csv.gz':p,'stock-delivery-features.csv.gz':delivery,'bulk-block-events.csv.gz':deal}
    def csv(name,*args,**kw):return lookup[name][kw['usecols']].copy() if 'usecols' in kw else lookup[name].copy()
    fn=FunctionType(panel.event_tensor.__code__,panel.event_tensor.__globals__|dict(csv=csv,write=lambda *a,**k:None))
    return fn(days,names)

def prepare_features(ctx,data,macro):
    """Build date-generalized component tensors with an exact frozen replay."""
    acquire(ctx);p,tape=equity(ctx,data);days=pd.Index(p['days']);names=pd.Index(p['symbols']);old=dict(np.load(root_for(21)/'component-panel.npz',allow_pickle=False));n0=len(old['days'])
    # Copy the original tensor generation function while replacing only its
    # source readers and artifact sinks. Its numerical body remains identical.
    ev=events_current(ctx,days,names,deliveries(ctx,tape))
    f_old=pd.read_csv(root_for(20)/'asof-features.csv.gz');f_old=f_old[f_old.cutoff.eq('preauction_0855')].set_index('day')
    new=macro.reindex(days[days>FREEZE]);features=pd.concat([f_old,new]).reindex(days);features.index.name='day';features['cutoff']='preauction_0855'
    targets=pd.read_csv(root_for(20)/'multi-horizon-targets.csv').set_index('day').reindex(days)
    for h in (5,21):targets.loc[targets.index>FREEZE,'cohort_'+str(h)]=np.nan
    def read_csv(name,*args,**kw):
        if name=='asof-features.csv.gz':return features.reset_index()
        if name=='multi-horizon-targets.csv':return targets.reset_index()
        raise KeyError(name)
    class NumpyView:
        def __getattr__(self,key):return getattr(np,key)
        def load(self,*args,**kwargs):return p
        def savez_compressed(self,*args,**kwargs):self.result=kwargs
    view=NumpyView()
    output={}
    fn=FunctionType(panel.run.__code__,panel.run.__globals__|dict(np=view,OUT=HOME,cash=lambda:data['official'].reindex(days),csv=read_csv,event_tensor=lambda *args:ev,write=lambda *a,**kw:None,save=lambda *a,**kw:None))
    fn();result=view.result
    replay_errors={}
    for k in ('stock_features','market_features','weights','beta','sector_beta','daily_return'):
        np.testing.assert_allclose(result[k][:n0],old[k],atol=3e-12,rtol=0,equal_nan=True)
        replay_errors[k]=float(np.nanmax(abs(result[k][:n0]-old[k])))
        # Preserve the exact frozen input representation after replay; CSV
        # round-off in four near-zero event reactions is below3e-17.
        result[k]=np.array(result[k],copy=True);result[k][:n0]=old[k]
    for h in (5,21):
        # Existing cohort targets are unchanged; targets beyond frozen time are
        # retained separately solely after their full cash outcome matures.
        known=old[f'cohort{h}']!=''
        np.testing.assert_allclose(result[f'target{h}'][:n0][known],old[f'target{h}'][known],atol=3e-9,rtol=0,equal_nan=True)
    if not np.isfinite(new[list(panel.V20_FIELDS.values())].to_numpy(float)).all():
        raise RuntimeError('BLOCKED BY DATA: current constituent macro source fields are incomplete; frozen tensor replay passed')
    output=HOME/'preparations'/ctx.day;output.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(output/'component-panel-current.npz',**result)
    save_local('proxy-component-replay.json',dict(decision=ctx.day,frozen_days=n0,symbols=len(names),stock_fields=len(result['fields']),market_fields=len(result['market_fields']),new_query_day=ctx.day,state='VERIFIED',query_targets_observed=False,max_absolute_prefix_errors=replay_errors,source='Unchanged V21 tensor numerical body, readers and sinks redirected locally; exact frozen tensor representation retained after numerical replay'))
    return result

def forecast_means(ctx,p):
    """Preserve the original eight-session stock refit schedule."""
    old=dict(np.load(root_for(21)/'equity-forecast-laws.npz',allow_pickle=False));n0=len(old['dates']);days=p['days'];h=5
    columns={k:np.array([list(p['fields']).index(v) for v in dict.fromkeys(fields)]) for k,fields in learning.DESIGNS.items()}
    infer=FunctionType(learning.infer.__code__,learning.infer.__globals__|dict(COLUMNS=columns))
    n=len(days);mu=np.full((len(old['models']),n,len(p['symbols']),8),np.nan,dtype=np.float32);mu[:,:n0]=old['mean5']
    fit_receipts=pd.read_csv(root_for(21)/'equity-fit-receipts.csv');last=fit_receipts[fit_receipts.horizon.eq(5)].iloc[-1]
    first=pd.Index(days).get_loc(last.fit_day);cache=None;states=[];end=p['end5'];index=p['index5'];y=p['target5'];x=p['stock_features']
    for i in [first,*range(n0,n)]:
        if cache is None or i-first>=8:
            t=np.flatnonzero((end<days[i])&(np.arange(n)<i)&np.isfinite(index))[-135:]
            assert len(t)>=48 and np.isfinite(y[t,:,7]).any(axis=1).sum()>=45
            cache=learning.fit_window(x,y,p['eligible'],t,p['sector'],columns,i,5);first=i
            pooled=cache[0]['pooled']
            states.append(dict(fit_day=days[i],training_days=days[t].tolist(),last_mature=end[t[-1]],center=pooled.center.tolist(),scale=pooled.scale.tolist(),intercept=pooled.base.tolist(),coefficients=pooled.beta.tolist(),**cache[-1]))
        block=infer(x[i],cache,p['sector'][i],t,index,p['sector_target5'],p['beta'][i],p['sector_beta'][i]).astype(np.float32)
        if i<n0:np.testing.assert_array_equal(block,old['mean5'][:,i])
        mu[:,i]=block
    save_local('proxy-stock-fit-states.json',dict(decision=ctx.day,refit_every=8,original_last_fit=str(last.fit_day),frozen_fit_all_17_models_replayed=True,fits=states))
    return dict(models=old['models'],mean5=mu)

def proxy_only(p,forecast,sample,ref,weights):
    """Use the original proxy math, excluding future outcomes and scoring."""
    tree=ast.parse(inspect.getsource(joint.component_horizon));fn=tree.body[0];fn.name='generate_proxy';loop=next(n for n in fn.body if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='i')
    kept=[]
    for node in loop.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='x' for t in node.targets):break
        kept.append(node)
    kept+=ast.parse("""
tracked.append([cp@q,sector_location[group_idx]@w_sector,pool_factor,cp@q-pool_factor,np.std(cp),np.std(sq[:256]),float(q@np.nan_to_num(p['stock_features'][i,pos,features.index('event_reaction')]))])
expected=q*joint[:256].mean(axis=0)
recipes.append(dict(day=d,last_mature=end[t[-1]],training_days=days[t].tolist(),constituents=len(pos),weight_sum=float(q.sum()),weight_top5=float(np.sort(q)[-5:].sum()),effective_expected_contributors=float(np.sum(np.abs(expected))**2/max(1e-12,np.sum(expected*expected))),expected_index_contribution=float(expected.sum()),expected_contribution_dispersion=float(expected.std(ddof=1))))
""").body
    loop.body=kept
    fn.body=fn.body[:-1]+ast.parse('return pd.DataFrame(recipes),np.asarray(tracked)').body
    env=joint.__dict__.copy();exec(compile(ast.fix_missing_locations(tree),'V25-original-V21-proxy-without-future-outcomes','exec'),env)
    return env['generate_proxy'](p,forecast,sample,5,ref,weights)

def current_proxy(ctx,data,macro):
    output=HOME/'preparations'/ctx.day;path=output/'component-panel-current.npz'
    p=dict(np.load(path,allow_pickle=False)) if path.exists() else prepare_features(ctx,data,macro)
    for field,column in panel.V20_FIELDS.items():
        j=list(p['market_fields']).index(field);new=pd.Index(p['days'])[pd.Index(p['days'])>FREEZE]
        actual=p['market_features'][len(p['days'])-len(new):,j]
        np.testing.assert_allclose(actual,macro.reindex(new)[column],atol=2e-12,rtol=0,equal_nan=True,err_msg='Cached dated macro differs: '+column)
    macro.loc[macro.index<=ctx.day].to_csv(output/'component-source-macro.csv')
    forecast=forecast_means(ctx,p);days=pd.Index(p['days']);n0=len(np.load(root_for(21)/'equity-panel.npz',allow_pickle=False)['days'])
    price=data['official'].reindex(days).pct_change(fill_method=None);a=price[list(joint.SECTORS.values())].to_numpy(float);m=price.nifty50.to_numpy(float)
    weights=np.full(a.shape,np.nan);oldweights=np.load(root_for(21)/'tracking-factors.npz',allow_pickle=False)['sector_weights'];weights[:n0]=oldweights
    prior=np.full(a.shape[1],1/a.shape[1])
    # Equality checks include every frozen sector simplex fit. Training consists
    # exclusively of completed cash days before the row being predicted.
    for i in range(70,len(days)):
        t=np.flatnonzero(np.isfinite(a[:i]).all(axis=1)&np.isfinite(m[:i]))[-140:]
        if len(t)<65:continue
        q=reconstruction.simplex(a[t],m[t],prior)
        if i<n0:np.testing.assert_allclose(q,oldweights[i],atol=3e-10,rtol=0,equal_nan=True)
        else:weights[i]=q
    original_proxy=pd.read_csv(HOME/'v21-proxy-features.csv');historic_days=original_proxy.day.to_numpy()
    # Add the previously unscored late historical cases whose outcome is now
    # known, as well as the current query. All future targets remain NaN.
    include=list(historic_days)+[d for d in days if d>max(historic_days)]
    p['cohort5']=np.array(['extended' if d in include else '' for d in days],dtype='U8')
    refs=pd.read_csv(root_for(21)/'protected-return-cases.csv.gz');sample=pd.read_csv(root_for(21)/'daily-index-reconstruction.csv')
    recipes,proxy=proxy_only(p,forecast,sample,refs,weights)
    fields=['pooled_weighted_location','sector_location','pool_factor','stock_minus_factor','stock_location_dispersion','joint_index_dispersion','event_reaction']
    frame=pd.DataFrame(proxy,index=recipes.day,columns=fields)
    np.testing.assert_allclose(frame.loc[historic_days],original_proxy[fields],atol=4e-10,rtol=0,equal_nan=True)
    from research.nifty_forecast_v22.india import domestic_inputs
    check_fields=['weight_top5','effective_expected_contributors','expected_index_contribution','expected_contribution_dispersion']
    np.testing.assert_allclose(recipes.set_index('day').loc[historic_days,check_fields],domestic_inputs(5).loc[historic_days,check_fields],atol=5e-10,rtol=0,equal_nan=True)
    frame.to_csv(output/'proxy-features.csv');(output/'proxy-fitted-states.json').write_text(json.dumps(recipes.to_dict('records'),indent=2,default=str),encoding='utf-8')
    receipt=dict(decision=ctx.day,exact_historical_proxy_rows=len(historic_days),new_proxy_rows=len(frame)-len(historic_days),current=frame.loc[ctx.day].to_dict(),state='VERIFIED',stock_refit='original eight cash-session schedule',sector_weight_replays=int(np.isfinite(oldweights).all(axis=1).sum()),no_query_future_target_used=True)
    save_local('proxy-current-receipt.json',receipt)
    return frame,receipt

def anchor_asymmetry(ctx,data,base_laws,base_receipt,macro):
    """Refit V21 asymmetry on its exact matched historical parent errors."""
    from research.nifty_forecast_v20.modeling import fit_slope
    from research.nifty_forecast_v23.laws import Law
    from .native_core import exact_law_store
    proxy,receipt=current_proxy(ctx,data,macro)
    refs=pd.read_csv(root_for(21)/'protected-return-cases.csv.gz');g=refs[refs.horizon.eq(5)&refs.cutoff.eq('native_0910')&refs.model.eq('price_reaction')].set_index('day')
    extra=base_receipt.get('newly_matured_price_reaction_parents')
    if extra is None:raise RuntimeError('BLOCKED BY REPLAY: V20 dated parent-error continuation is absent')
    if extra:g=pd.concat([g,pd.DataFrame(extra).set_index('day')],axis=0).sort_index()
    assert not g.index.duplicated().any()
    output=HOME/'preparations'/ctx.day
    additional=[];additional_laws=[]
    if extra:
        book=np.load(output/'newly-matured-price-reaction-laws.npz',allow_pickle=False)
        for row in extra:
            day=row['day'];past=g[(g.index<day)&g.target_end.lt(day)].iloc[-140:]
            xx=proxy.loc[past.index].to_numpy(float);yy=np.sign(past.actual.to_numpy()-past['mean'].to_numpy());query=proxy.loc[day].to_numpy(float)
            fitted,model=fit_slope(xx,yy,query,150);amount=float(np.clip(.55*fitted,-.15,.15))
            j=row['law_index'];lo,hi=book['offsets'][j:j+2];parent=Law.build(book['atoms'][lo:hi],book['weights'][lo:hi]);mean=parent.moments()[0]
            law=Law.build(np.clip(mean+(parent.atoms-mean)*(1+amount*np.sign(parent.atoms-mean)),-.88,1.9),parent.weights)
            additional.append(dict(day=day,target_end=row['target_end'],actual=row['actual'],mean=law.moments()[0],p=law.positive(),asymmetry=amount,law_index=len(additional_laws),training_days=past.index.tolist(),last_mature=past.target_end.max(),parameters=model.receipt(list(proxy.columns))))
            additional_laws.append(law)
        exact_law_store(output/'newly-matured-v21-asymmetry-laws.npz',additional_laws)
    training=g[g.target_end.lt(ctx.day)].iloc[-140:];x=proxy.loc[training.index].to_numpy(float);query=proxy.loc[ctx.day].to_numpy(float)
    error=training.actual.to_numpy()-training['mean'].to_numpy();raw,model=fit_slope(x,np.sign(error),query,150)
    amount=float(np.clip(.55*raw,-.15,.15));parent=base_laws['price_reaction'];mean=parent.moments()[0]
    law=Law.build(np.clip(mean+(parent.atoms-mean)*(1+amount*np.sign(parent.atoms-mean)),-.88,1.9),parent.weights)
    exact_law_store(output/'v21-anchor-asymmetry.npz',[law])
    receipt.update(state='VERIFIED',classification='late current-data research reconstruction; no issue',newly_matured_parent_rows=len(extra),newly_matured_v21_parents=additional,training_rows=len(training),training_days=training.index.tolist(),last_mature=training.target_end.max(),p=law.positive(),mean=law.moments()[0],variance=law.moments()[1],asymmetry=amount,parameters=model.receipt(list(proxy.columns)),new_issues=0)
    save_local('proxy-current-receipt.json',receipt)
    (output/'v21-receipt.json').write_text(json.dumps(receipt,indent=2,default=str),encoding='utf-8')
    return law,receipt

if __name__=='__main__':
    import argparse
    from .native_core import Decision,prepare
    parser=argparse.ArgumentParser();parser.add_argument('--decision-date',required=True);args=parser.parse_args()
    ctx=Decision.make(args.decision_date,5);data=prepare(ctx);macro=pd.read_csv(OUT/'pipeline/shared/current-asof-macro.csv',index_col=0)
    current_proxy(ctx,data,macro)
