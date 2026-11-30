"""Adversarial date, information-vintage, full-law and transport checks."""
import tempfile,copy
from .pipeline import *

def main():
    rows=[]
    def check(name,fn):
        result=fn();assert result is not False,name;rows.append(dict(test=name,passed=True))
    def fails(fn,state=None):
        try:fn()
        except PipelineFailure as e:
            if state is not None:assert e.state==state,(e.state,state)
            return True
        raise AssertionError('Expected fail-closed rejection')
    check('Nov24holiday excluded,Nov25 previous completedNov23',lambda:Decision.make('2026-11-25').completed_session=='2026-11-23')
    check('Jan15closure used only afterJan12announcement',lambda:'2026-01-15' in sessions('2026-01-09') and '2026-01-15' not in sessions('2026-01-12'))
    check('Feb1special session followsJan16announcement',lambda:'2026-02-01' not in sessions('2026-01-15') and '2026-02-01' in sessions('2026-01-16'))
    check('Nov8Muhurat session retained',lambda:'2026-11-08' in sessions('2026-11-26'))
    check('Native weekly calendar includesDec2 endpoint',lambda:Decision.make('2026-11-26',5).targets[-1]=='2026-12-02')
    check('Native21session calendar endsDec24',lambda:Decision.make('2026-11-26',21).targets[-1]=='2026-12-24')
    for name,kwargs in [('holiday',dict(day='2026-11-24')),('wrong0911',dict(day='2026-11-26',timestamp='2026-11-26T09:11:00+05:30')),('timezone missing',dict(day='2026-11-26',timestamp='2026-11-26T09:10:00')),('wrong0856',dict(day='2026-11-26',information_cutoff='2026-11-26T08:56:00+05:30')),('stale reference',dict(day='2026-11-26',completed_session='2026-11-23')),('2027target',dict(day='2026-12-31')),('microsecondbackdate',dict(day='2026-11-26',timestamp='2026-11-26T09:10:00.000001+05:30'))]:
        check(name+' rejected',lambda kw=kwargs:fails(lambda:Decision.make(**kw),'BLOCKED BY CALENDAR'))
    check('IncompleteNov26daily bar cannot prepareNov27before1630',lambda:fails(lambda:core_inputs(Decision.make('2026-11-27')),'BLOCKED BY DATA'))
    check('No complete law is issueable from dryrunmetadata',lambda:fails(lambda:validate_snapshot(dict(decision_date='2026-11-26',classification='current-data dry-run')),'BLOCKED BY DATA'))
    home=OUT/'pipeline/verification';home.mkdir(parents=True,exist_ok=True)
    fixture=home/'source-fixture.txt';fixture.write_text('read-only source fixture',encoding='utf-8')
    source=dict(file=rel(fixture),sha256=sha(fixture),received_at_utc='2026-11-26T03:26:00+00:00')
    check('Late source after0855 blocked',lambda:fails(lambda:validate_snapshot(dict(decision_date='2026-11-26',classification='genuine staged input snapshot',sources=[source])),'MISSED CUTOFF'))
    bad=source|dict(sha256='0'*64,received_at_utc='2026-11-26T03:00:00+00:00')
    check('Source hash poison blocked',lambda:fails(lambda:check_file(bad),'BLOCKED BY DATA'))
    # Full causal phase fit: alter all unmatured responses, including rows
    # whose reference precedes the fold but whose target ends within it.
    x=pd.read_csv(V8/'native.csv',index_col=0);y=pd.read_csv(V6/'labels-5.csv',index_col=0);anchor='2026-10-30';pos=pd.Series(np.arange(len(x)),index=x.index)
    a=phase_prepare(x,y,anchor,pos);yy=y.copy();mask=yy.endpoint.isna()|yy.endpoint.ge(anchor);yy.loc[mask,'return']=777.
    b=phase_prepare(x,yy,anchor,pos)
    for which in ['outer','inner']:
        for k in a[which]['phases']:np.testing.assert_array_equal(a[which]['phases'][k]['beta'],b[which]['phases'][k]['beta'])
    rows.append(dict(test='Every phase coefficient unchanged after poisoning unmatured future labels',passed=True,training_rows=len(a['training']),latest_label=y.loc[a['training'],'endpoint'].max()))
    # Actual exclusive creation exercised in a test namespace; never a fake
    # forecast in forward/issues and never a caller-clock override in issue().
    immutable=home/'exclusive-write-fixture.json'
    if immutable.exists():immutable.unlink()
    with immutable.open('x') as f:f.write('{}')
    try:
        with immutable.open('x') as f:f.write('mutated')
    except FileExistsError:rows.append(dict(test='Exclusive immutable record rejects second write',passed=True))
    else:raise AssertionError('Exclusive creation unexpectedly overwrote')
    # Reconstruct several independent post-freeze dates with their own prior
    # cash sessions, option lags, target lists and November held phase fit.
    general=[]
    for day in ['2026-11-19','2026-11-20','2026-11-23','2026-11-25','2026-11-26']:
        ctx=Decision.make(day);data=prepare(ctx);save_preparation(ctx,data,'date-generalization')
        assert data['cash'].index[-1]==ctx.completed_session
        assert data['notes']['v14_21']['last_mature']<ctx.completed_session
        general.append(dict(decision=day,reference=ctx.completed_session,phase_fold=ctx.folded_reference,weekly_target=Decision.make(day,5).targets[-1],monthly_target=ctx.targets[-1],new_completed_rows=len(ctx.new_sessions),weekly_p=data['laws'][5].positive(),monthly_p=data['laws'][21].positive(),latest_monthly_label=data['notes']['v14_21']['last_mature']))
    rows.append(dict(test='Five distinct completed-date native generations with actual calendar and strict maturity',passed=True,dates=5))
    pd.DataFrame(general).to_csv(home/'date-generalization.csv',index=False)
    emit(home/'checks.json',dict(checked_at_utc=now(),state='VERIFIED',passed=len(rows),failed=0,tests=rows,scope='Engineering data-clock/forecast transport tests; not a claim of statistical superiority',new_issues=0))
    print('VERIFIED',len(rows),'engineering gates and5 independentlydated native core generations',flush=True)

if __name__=='__main__':main()
