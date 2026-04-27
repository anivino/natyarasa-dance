from backend.app.domains.auth.security import PasswordHasher, hash_session_token


def test_password_hasher_verifies_correct_password() -> None:
    hasher = PasswordHasher()

    password_hash = hasher.hash("correct horse battery staple")

    assert hasher.verify("correct horse battery staple", password_hash)
    assert not hasher.verify("wrong password", password_hash)


def test_password_hashes_use_unique_salts() -> None:
    hasher = PasswordHasher()

    first_hash = hasher.hash("same password")
    second_hash = hasher.hash("same password")

    assert first_hash != second_hash
    assert hasher.verify("same password", first_hash)
    assert hasher.verify("same password", second_hash)


def test_session_token_hash_is_stable_and_non_reversible_shape() -> None:
    token_hash = hash_session_token("raw-token")

    assert token_hash == hash_session_token("raw-token")
    assert token_hash != "raw-token"
    assert len(token_hash) == 64
