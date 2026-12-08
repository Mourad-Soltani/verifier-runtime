# STUB — do not implement until legal_clause.status ∈ {go, reframe, deferred, pilot1, pilot1_pass, certified}
from verifier_runtime.cascade import VerifierCheck


def check_legal_clause(claim: object) -> VerifierCheck:
    raise NotImplementedError("legal_clause verifier not implemented — see types.yaml")
