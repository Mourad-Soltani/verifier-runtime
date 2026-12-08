# STUB — do not implement until medical_review.status ∈ {go, reframe, deferred, pilot1, pilot1_pass, certified}
from verifier_runtime.cascade import VerifierCheck


def check_medical_review(claim: object) -> VerifierCheck:
    raise NotImplementedError(
        "medical_review verifier not implemented — see types.yaml"
    )
