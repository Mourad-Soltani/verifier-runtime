# STUB — do not implement until compliance_structured.status ∈ {go, reframe, deferred, pilot1, pilot1_pass, certified}
from verifier_runtime.cascade import VerifierCheck


def check_compliance_structured(claim: object) -> VerifierCheck:
    raise NotImplementedError(
        "compliance_structured verifier not implemented — see types.yaml"
    )
