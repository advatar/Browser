// Synthetic public Journal API test. No network, signature, provider or admission stub.
use advatar_action::{
    decide_authorize_effect_v1::ConsumptionLedger,
    execution_journal::{Binding, Journal, State},
};
use serde_json::json;
use std::time::Instant;

fn proposed(n: usize) -> Binding {
    let digest = |i: usize| format!("sha256:{i:064x}");
    Binding {
        intent_id: format!("intent-{n}"),
        instance_key: format!("instance:{}:{}", digest(100 + n), digest(200 + n)),
        effect_digest: digest(100 + n),
        instance_digest: digest(200 + n),
        request_digest: digest(300 + n),
        authorization_digest: digest(400 + n),
        gem_digest: digest(500 + n),
        target: serde_json::from_value(json!({"schema":"action.poppy-http-journal-target/1",
            "coordination_digest":digest(600+n),"request_digest":digest(300+n)}))
        .unwrap(),
    }
}

#[test]
fn honest_interruption() {
    for stage in 0..=2 {
        let root = tempfile::tempdir().unwrap();
        let j = Journal::open(root.path()).unwrap();
        let b = proposed(stage);
        let mut a = j.prepare(b.clone()).unwrap();
        assert!(a.dispatching().is_err());
        assert!(a.consume_pair(&b.intent_id, "wrong").is_err());
        assert!(!j.is_spent(&b.intent_id).unwrap());
        a.consume_pair(&b.intent_id, &b.instance_key).unwrap();
        let id = a.id().to_owned();
        if stage > 0 {
            a.dispatching().unwrap();
        }
        if stage == 2 {
            a.provider_accepted().unwrap();
        }
        assert!(j.reconcile(&id).is_err());
        drop(a);
        drop(j);
        for _ in 0..2 {
            let j = Journal::existing(root.path()).unwrap();
            let r = j.reconcile(&id).unwrap();
            assert_eq!(
                r.state,
                if stage == 0 {
                    State::Failed
                } else {
                    State::Unknown
                }
            );
            assert_eq!(r.binding, b);
            assert!(r.observation.is_none());
            assert!(j.is_spent(&b.instance_key).unwrap() && j.is_spent(&b.intent_id).unwrap());
            assert!(
                j.prepare(b.clone())
                    .unwrap()
                    .consume_pair(&b.intent_id, &b.instance_key)
                    .is_err()
            );
        }
    }
}

#[test]
fn bounded_journal() {
    for count in [1, 8, 32] {
        let root = tempfile::tempdir().unwrap();
        let db = root.path().join("execution.sqlite3");
        let j = Journal::open(root.path()).unwrap();
        let before = db.metadata().unwrap().len();
        for n in 0..count {
            let b = proposed(n);
            let start = Instant::now();
            let mut a = j.prepare(b.clone()).unwrap();
            a.consume_pair(&b.intent_id, &b.instance_key).unwrap();
            let reserve = start.elapsed().as_micros();
            let t = Instant::now();
            a.dispatching().unwrap();
            a.provider_accepted().unwrap();
            let dispatch = t.elapsed().as_micros();
            let id = a.id().to_owned();
            drop(a);
            let t = Instant::now();
            let reopened = Journal::existing(root.path()).unwrap();
            assert_eq!(reopened.reconcile(&id).unwrap().state, State::Unknown);
            println!(
                "SAMPLE {count} {n} {reserve} {dispatch} {} {} {}",
                t.elapsed().as_micros(),
                start.elapsed().as_micros(),
                db.metadata().unwrap().len() - before
            );
        }
        assert_eq!(j.records().unwrap().len(), count);
    }
}
