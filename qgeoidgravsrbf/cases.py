"""Names of the parameter-estimation cases."""

_ALIASES = {
    "1VC": "1VCE",
    "1VCLC": "1VCE_LC",
    "SigmasVC": "SigmasVCE",
    "SigmasVCLC": "SigmasVCE_LC",
}


def normalize_case(name):
    """Resolve a legacy case name to the name used in new outputs."""
    return _ALIASES.get(name, name)
