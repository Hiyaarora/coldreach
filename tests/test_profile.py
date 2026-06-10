from coldreach.profile import PROFILE, signature


def test_profile_has_required_fields():
    for key in ["name", "role", "phone", "email", "linkedin", "github",
                "target_role", "current_company", "months", "proof", "availability"]:
        assert PROFILE.get(key)


def test_signature_block():
    sig = signature()
    assert sig.startswith("Thanks & regards,")
    assert "Hiya Arora" in sig and "9466326125" in sig
    assert "github" not in sig.lower() and "linkedin" not in sig.lower()
