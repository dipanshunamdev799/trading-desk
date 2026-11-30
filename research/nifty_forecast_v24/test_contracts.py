"""Material distribution and forecast transport contract tests (no network)."""
import unittest
from scipy.special import logit
from .common import *
from .laws import Law,sign_projection,mean_preserving_sign,shape_map
from .experiment import decreasing,threshold_law,delayed_probability
from .calibration import logistic_fit,logistic_predict,auc
from .pipeline import validate_snapshot,DependencyFailure,issue

class DistributionContracts(unittest.TestCase):
    def test_sign_projection_zero_mass_and_conditionals(self):
        law=Law.build([-.04,-.01,0,.01,.06],[.1,.2,.2,.1,.4])
        projected,status=sign_projection(law,.3)
        self.assertTrue(status.startswith('exact'))
        self.assertAlmostEqual(projected.positive(),.3)
        self.assertAlmostEqual(projected.cdf(0)-projected.cdf(0,False),.2)
        np.testing.assert_allclose(projected.weights[projected.atoms<0]/.5,law.weights[law.atoms<0]/.3)
        np.testing.assert_allclose(projected.weights[projected.atoms>0]/.3,law.weights[law.atoms>0]/.5)

    def test_missing_sign_and_degenerate_support(self):
        for law in [Law.build([0]),Law.build([.01,.02]),Law.build([-.02,-.01])]:
            result,status=sign_projection(law,.5)
            self.assertTrue(status.startswith('infeasible'))
            np.testing.assert_array_equal(result.atoms,law.atoms)
            np.testing.assert_array_equal(result.weights,law.weights)
        with self.assertRaises(ValueError):shape_map(Law.build([.01]),Law.build([-.02,.02]),'mean_variance')
        with self.assertRaises(ValueError):shape_map(Law.build([.01]),Law.build([-.02,.02]),'median_idr')

    def test_mean_constrained_projection(self):
        law=Law.build([-.10,-.04,-.01,.01,.05,.10])
        result,status=mean_preserving_sign(law,.60)
        self.assertTrue(status.startswith('exact'))
        self.assertAlmostEqual(result.positive(),.60,places=10)
        self.assertAlmostEqual(result.moments()[0],law.moments()[0],places=10)
        result,status=mean_preserving_sign(Law.build([-.01,.01]),.9)
        self.assertTrue(status.startswith('infeasible'))

    def test_ordered_threshold_law_and_tail_support(self):
        ordered=decreasing([.95,.90,.91,.60,.70,.20,.10])
        self.assertTrue(np.all(np.diff(ordered)<=0))
        law=threshold_law(Law.build([-.1,.03,.1]),np.array([-.15,.12]),np.arange(-3,4)*.01,ordered,4)
        np.testing.assert_allclose([1-law.cdf(k) for k in np.arange(-3,4)*.01],ordered,atol=1e-12)
        self.assertGreater(law.atoms.min(),-1)
        self.assertTrue(np.all(np.diff(law.quantiles(np.linspace(0,1,101)))>=0))

    def test_rank_ties_survive_law_representation(self):
        self.assertEqual(auc([.5,.5+1e-16,.5,.5-1e-16],[0,1,1,0]),.5)

    def test_delayed_control_warmup_is_unchanged(self):
        p=np.arange(10)*.01+.4;shape=p+.08
        for i in range(5):self.assertEqual(delayed_probability(p,shape,i),p[i])
        self.assertAlmostEqual(delayed_probability(p,shape,5),p[5]+.08)

    def test_future_poison_does_not_enter_past_fit(self):
        p=np.linspace(.2,.8,100);y=np.arange(100)%2==0
        mature=np.arange(100)+21;at=70;tr=np.flatnonzero(mature<at)[-126:]
        a=logistic_fit(p[tr],y[tr]);poison=y.copy();poison[mature>=at]=~poison[mature>=at]
        b=logistic_fit(p[tr],poison[tr])
        np.testing.assert_array_equal(a['beta'],b['beta'])
        self.assertEqual(logistic_predict(a,p[at]),logistic_predict(b,p[at]))

class TransportContracts(unittest.TestCase):
    def test_missing_dependencies_fail_closed(self):
        source=OUT/'registration.json'
        snapshot=dict(classification='current-data dry-run',sources=[dict(file=str(source.relative_to(ROOT)),sha256=sha(source),received_at_utc='2026-11-26T02:00:00+00:00')],verified_nodes=[])
        with self.assertRaisesRegex(DependencyFailure,'Unverified'):validate_snapshot(snapshot,'2026-11-26T09:10:00+05:30')

    def test_missing_source_receipts_fail_closed(self):
        with self.assertRaisesRegex(DependencyFailure,'source receipts'):validate_snapshot(dict(classification='current-data dry-run',sources=[],verified_nodes=[]),'2026-11-26T09:10:00+05:30')

    def test_node_names_alone_are_not_verification(self):
        from .pipeline import dependency_graph
        source=OUT/'registration.json'
        snapshot=dict(classification='current-data dry-run',sources=[dict(file=str(source.relative_to(ROOT)),sha256=sha(source),received_at_utc='2026-11-26T02:00:00+00:00')],verified_nodes=[n['id'] for n in dependency_graph()])
        with self.assertRaisesRegex(DependencyFailure,'node replay'):validate_snapshot(snapshot,'2026-11-26T09:10:00+05:30')

    def test_dry_run_and_missed_cutoff_cannot_issue(self):
        import uuid
        from unittest.mock import patch
        from . import pipeline
        path=(OUT/'pipeline'/('negative-transport-test-'+uuid.uuid4().hex+'.json')).resolve()
        self.assertTrue(path.is_relative_to(OUT.resolve()))
        try:
            with path.open('x',encoding='utf-8') as output:json.dump(dict(cutoff='2025-01-02T09:10:00+05:30',classification='current-data dry-run'),output)
            with patch.object(pipeline,'validate_snapshot',return_value=True):
                with self.assertRaisesRegex(DependencyFailure,'dry-run'):issue(path)
            path.write_text(json.dumps(dict(cutoff='2025-01-02T09:10:00+05:30',classification='genuine staged input snapshot')),encoding='utf-8')
            with patch.object(pipeline,'validate_snapshot',return_value=True):
                with self.assertRaisesRegex(DependencyFailure,'outside'):issue(path)
        finally:path.unlink(missing_ok=True)

    def test_late_input_rejected_before_dependencies(self):
        source=OUT/'registration.json'
        snapshot=dict(classification='current-data dry-run',sources=[dict(file=str(source.relative_to(ROOT)),sha256=sha(source),received_at_utc='2026-11-26T03:26:00+00:00')],verified_nodes=[])
        with self.assertRaisesRegex(DependencyFailure,'after'):validate_snapshot(snapshot,'2026-11-26T09:10:00+05:30')

    def test_bad_source_hash_rejected(self):
        source=OUT/'registration.json'
        snapshot=dict(classification='current-data dry-run',sources=[dict(file=str(source.relative_to(ROOT)),sha256='0'*64,received_at_utc='2026-11-26T02:00:00+00:00')],verified_nodes=[])
        with self.assertRaisesRegex(DependencyFailure,'checksum'):validate_snapshot(snapshot,'2026-11-26T09:10:00+05:30')

    def test_pre2025_state_rejected(self):
        source=OUT/'registration.json'
        snapshot=dict(classification='current-data dry-run',sources=[dict(file=str(source.relative_to(ROOT)),sha256=sha(source),received_at_utc='2026-11-26T02:00:00+00:00',observation_start='2024-12-31')],verified_nodes=[])
        with self.assertRaisesRegex(DependencyFailure,'Pre-2025'):validate_snapshot(snapshot,'2026-11-26T09:10:00+05:30')

if __name__=='__main__':unittest.main()
