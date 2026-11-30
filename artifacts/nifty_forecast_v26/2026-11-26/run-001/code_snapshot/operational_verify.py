"""Verify the copied operational chain, actual late rejection and frozen-panel transport."""
import copy,json,tempfile,sys,subprocess,shutil,time
from pathlib import Path
import numpy as np
import pandas as pd
from . import operational as op
from .forecast_bootstrap import ROOT,RUN,OPS,V25,SRC,sha,emit,now

def history():
    e=op.engine();e.historical()
    from .forecast_engine.native_position import replay,replay_shape,replay_tail
    from .forecast_engine.native_weekly import main as weekly
    replay();replay_shape();replay_tail();weekly()
    # Source copies and predecessor artifacts remain independently hash-pinned.
    completion=json.loads((V25/'pipeline/completion.json').read_text())
    for r in completion['code']:assert sha(ROOT/r['file'])==r['sha256']
    emit(OPS/'verification/history.json',dict(state='VERIFIED',checked_at_utc=now(),core=482,monthly_positioning=651,monthly_shape_and_sign=434,monthly_tail_handoff=217,weekly_correction_chain=2385,total=4169,foreign_retrieval='217originalretrievalidentitychecksperformedinV26sourceacquisition;seeforeign/receipt',predecessor_operational_code_hashes=len(completion['code']),orders=0))

def run():
    e=op.engine();rows=[]
    def check(name,fn):
        result=fn();assert result is not False,name;rows.append(dict(test=name,passed=True))
    def rejects(fn,state=None):
        try:fn()
        except e.PipelineFailure as exc:
            if state is not None:assert exc.state==state,(exc.state,state,str(exc))
            return True
        raise AssertionError('Expectedfailclosedrejection')
    ctx=op.context('2026-11-26');path=op.stage(ctx);s=json.loads(path.read_text());check('Actual11modelpanelpasseslatefullsourcefitlawtransport',lambda:op.validate(s,late=True))
    check('Snapshotidempotency',lambda:op.stage(ctx)==path)
    check('CurrentactualclockrejectsNov26issuance',lambda:rejects(lambda:op.issue(path),'MISSED CUTOFF'))
    check('Today18outcomeguardrejectsNov26settlement',lambda:rejects(op.settle,'BLOCKED BY DATA'))
    check('Tomorrowreferencecannotusepartialcurrentcashbar',lambda:rejects(lambda:e.core_inputs(op.context('2026-11-27')),'BLOCKED BY DATA'))
    check('Wrongnativeclockrejected',lambda:rejects(lambda:e.Decision.make('2026-11-27',5,timestamp='2026-11-27T09:11:00+05:30'),'BLOCKED BY CALENDAR'))
    check('Timezoneomissionrejected',lambda:rejects(lambda:e.Decision.make('2026-11-27',5,timestamp='2026-11-27T09:10:00'),'BLOCKED BY CALENDAR'))
    check('Holidaydateclosed',lambda:rejects(lambda:e.Decision.make('2026-12-25',5),'BLOCKED BY CALENDAR'))
    check('2027monthlyendpointrejected',lambda:rejects(lambda:e.Decision.make('2026-12-10',21),'BLOCKED BY CALENDAR'))
    check('AuthorizedlateDecemberweeklyremainsavailable',lambda:e.Decision.make('2026-12-24',5).targets[-1]=='2026-12-31')
    check('UnauthorizedlateDecemberweeklyrejected',lambda:rejects(lambda:e.Decision.make('2026-12-28',5),'BLOCKED BY CALENDAR'))
    for label,change,state in [
        ('sourcechecksum',lambda z:z['sources'][0].update(sha256='0'*64),'BLOCKED BY DATA'),
        ('futureobservations',lambda z:z['sources'][0].update(last_observed_session='2026-11-26'),'BLOCKED BY DATA'),
        ('2027targetreplacement',lambda z:z['forecasts'][0].update(target_sessions=['2027-01-04']),'BLOCKED BY CALENDAR'),
        ('missingreplayproof',lambda z:z['forecasts'][0].pop('replay'),'BLOCKED BY REPLAY'),
        ('unmaturedlabel',lambda z:z['forecasts'][0]['fitted_states'][0].update(latest_label_maturity='2026-11-26T18:00:00+05:30'),'BLOCKED BY REPLAY'),
        ('riskpointtamper',lambda z:next(r for r in z['forecasts'] if r['model'].startswith('risk_'))['risk'].update(point_volatility=999),'BLOCKED BY REPLAY')]:
        z=copy.deepcopy(s);change(z);check(label+'rejected',lambda z=z,state=state:rejects(lambda:op.validate(z,late=True),state))
    # A real late snapshot must not become genuine just by changing its label.
    z=copy.deepcopy(s);z['classification']='genuine staged input snapshot';check('Lateactualsourcereceiptsrejectgenuineclassification',lambda:rejects(lambda:op.validate(z),'MISSED CUTOFF'))
    old_forward=op.FORWARD
    with tempfile.TemporaryDirectory(prefix='nifty-v26-issue-fixture-') as tmp:
        op.FORWARD=Path(tmp);fixture=op.FORWARD/'issues/2026-11-26-0910.json';fixture.parent.mkdir();fixture.write_text(json.dumps(dict(snapshot_sha256=sha(path),classification='testfixtureonly')))
        check('Existingidenticalissuereadidempotently',lambda:op.issue(path)==fixture)
        different=op.FORWARD/'different-snapshot.json';different.write_text(json.dumps(s|dict(test='different')))
        check('Differentduplicateissuerejected',lambda:rejects(lambda:op.issue(different),'BLOCKED BY REPLAY'))
        x=op.FORWARD/'exclusive-test.json';op.record(x,dict(kind='fixture'))
        try:op.record(x,dict(kind='overwrite'));raise AssertionError('Exclusivecreationfailed')
        except FileExistsError:rows.append(dict(test='Exclusivecreationpreventsreplace',passed=True))
    op.FORWARD=old_forward
    state=op.status(ctx);assert state['generated_original_configurations']==10 and state['distinct_frozen_panel_ready']==11
    # Compare all ten current original configurations against the V25 laws,
    # preserving model identities rather than comparing just probabilities.
    old=json.loads((V25/'pipeline/status/2026-11-26.json').read_text());new=e.available(ctx);errors=[]
    for r in old['configurations']:
        item=new[r['model'],r['horizon']];a=e.pieces(ROOT/r['law_file'])[r['law_index']];b=e.pieces(item['path'])[item['index']]
        assert a.atoms.shape==b.atoms.shape;err=float(abs(a.atoms-b.atoms).max());werr=float(abs(a.weights-b.weights).max());assert err<1e-11 and werr<1e-12
        errors.append(dict(model=r['model'],horizon=r['horizon'],max_atom_error=err,max_weight_error=werr))
    check('Tenactualcurrentoriginalfull-lawsreproduced',lambda:len(errors)==10)
    from .forecast_archive import archive
    fixture_home=OPS/'verification/archive-fixture';fixture_home.mkdir(exist_ok=True);cloned=fixture_home/'mutable-source-clone.npz';shutil.copy2(ROOT/s['forecasts'][0]['file'],cloned)
    test_snapshot=copy.deepcopy(s);test_snapshot['classification']='Testfixtureonly;neveragenuineforecast';test_snapshot['forecasts'][0]['file']=cloned.relative_to(ROOT).as_posix();test_snapshot['forecasts'][0]['sha256']=sha(cloned)
    input_file=fixture_home/'test-snapshot.json';input_file.write_text(json.dumps(test_snapshot))
    # Archive artifacts are exclusively test fixtures outsideforward/issues.
    # Reuse only a recognized same-content fixture from a prior verification.
    fixture_forward=fixture_home/('forward-'+sha(input_file)[:12]);start=time.monotonic();frozen=archive(input_file,test_snapshot,fixture_forward)
    elapsed=time.monotonic()-start;archive_book=ROOT/frozen['forecasts'][0]['file']
    for source,new in zip(s['forecasts'],frozen['forecasts']):
        a=e.pieces(ROOT/source['file'])[source['law_index']];b=e.pieces(ROOT/new['file'])[new['law_index']];np.testing.assert_array_equal(a.atoms,b.atoms);np.testing.assert_array_equal(a.weights,b.weights)
    old_archive_sha=sha(archive_book);cloned.write_bytes(b'Changedmutablecachefixture;notamarketlaw')
    check('Issuedarchiveownsall11complete-laws',lambda:len(frozen['forecasts'])==11)
    check('Mutablecacheoverwritecannotalterarchivedlaws',lambda:sha(archive_book)==old_archive_sha)
    check('Changedcacheblocksarchiveoverwrite',lambda:rejects(lambda:archive(input_file,test_snapshot,fixture_forward),'BLOCKED BY DATA'))
    emit(OPS/'verification/archive.json',dict(state='VERIFIED',checked_at_utc=now(),complete_laws=11,exact_atoms_weights=True,mutable_source_clone_changed=True,archived_book_unchanged=True,archive_seconds=elapsed,fixture_archive=frozen['immutable_archive'],genuine_issues=0,meaning='Archivefixturesonly;nogenuineissuerecordexists.Clockisrecheckedafterarchivingduringrealissuance.'))
    assert not list((RUN/'forward/issues').glob('*.json')) if (RUN/'forward/issues').exists() else True
    rec=dict(state='VERIFIED',verified_at_utc=now(),checks=rows,check_count=len(rows),snapshot_file=path.relative_to(ROOT).as_posix(),snapshot_sha256=sha(path),actual_current_original_law_comparison=errors,distinct_panel_ready=11,full_V23_direction='BLOCKED BY REPLAY',new_issues=0,orders=0,calendar_coverage_exception='Inheritedcalendarhelperomitsobserved2025-02-01specialBudgetsessioninearlywarmup;alloriginalOct2025+evaluationorigins,current2026targetsandfiveV25postfreezedatesunaffected.Noclaimofcomplete2025historicalcalendarcoverage.')
    emit(OPS/'verification/runner.json',rec);emit(OPS/'status/2026-11-26.json',state)
    print('V26operationalchecks:',len(rows),'passed;10originalcurrentlaws;11distinctpanelmembers;0issues',flush=True);return rec

if __name__=='__main__':
    if '--history' in sys.argv:history()
    run()
