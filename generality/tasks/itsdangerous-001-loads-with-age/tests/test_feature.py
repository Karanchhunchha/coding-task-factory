import time

import pytest
from itsdangerous import BadSignature
from itsdangerous import SignatureExpired
from itsdangerous import TimedSerializer
from itsdangerous import URLSafeTimedSerializer


def test_loads_with_age_roundtrip():
    s = TimedSerializer("secret")
    token = s.dumps({"a": 1})
    payload, age = s.loads_with_age(token)
    assert payload == {"a": 1}
    assert 0 <= age <= 5


def test_loads_with_age_respects_max_age():
    s = TimedSerializer("secret")
    token = s.dumps("x")
    with pytest.raises(SignatureExpired):
        s.loads_with_age(token, max_age=-1)


def test_loads_with_age_bad_signature():
    s = TimedSerializer("secret")
    token = s.dumps("x")
    with pytest.raises(BadSignature):
        s.loads_with_age(token + "tampered")


def test_age_agrees_with_return_timestamp():
    s = TimedSerializer("secret")
    token = s.dumps("x")
    payload, ts = s.loads(token, return_timestamp=True)
    payload2, age = s.loads_with_age(token)
    assert payload2 == payload
    assert abs(age - (int(time.time()) - int(ts.timestamp()))) <= 2


def test_urlsafe_timed_inherits_loads_with_age():
    s = URLSafeTimedSerializer("secret")
    token = s.dumps([1, 2])
    payload, age = s.loads_with_age(token)
    assert payload == [1, 2]
    assert age >= 0
