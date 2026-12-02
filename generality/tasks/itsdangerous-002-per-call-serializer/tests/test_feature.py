import io
import json

import pytest
from itsdangerous import BadPayload
from itsdangerous import Serializer
from itsdangerous import URLSafeSerializer


class ReverseCodec:
    """Binary payload codec: JSON-encode, then reverse the bytes."""

    def dumps(self, obj):
        return json.dumps(obj).encode("utf-8")[::-1]

    def loads(self, payload):
        return json.loads(payload[::-1].decode("utf-8"))


class UpperCodec:
    """Text payload codec: upper-cased JSON."""

    def dumps(self, obj):
        return json.dumps(obj).upper()

    def loads(self, payload):
        return json.loads(payload.lower())


def test_dumps_loads_with_override_codec():
    s = Serializer("secret")
    token = s.dumps({"a": 1}, serializer=ReverseCodec())
    assert isinstance(token, bytes)
    assert s.loads(token, serializer=ReverseCodec()) == {"a": 1}


def test_override_token_not_readable_by_default_codec():
    s = Serializer("secret")
    token = s.dumps({"a": 1}, serializer=ReverseCodec())
    with pytest.raises(BadPayload):
        s.loads(token)


def test_instance_serializer_unchanged_after_override():
    s = Serializer("secret")
    default_token = s.dumps({"a": 1})
    s.dumps({"a": 1}, serializer=ReverseCodec())
    assert s.loads(default_token) == {"a": 1}
    assert s.loads(s.dumps({"a": 1})) == {"a": 1}


def test_text_override_codec_returns_str_token():
    s = Serializer("secret")
    token = s.dumps([1, 2], serializer=UpperCodec())
    assert isinstance(token, str)
    assert s.loads(token, serializer=UpperCodec()) == [1, 2]


def test_urlsafe_serializer_honours_override():
    s = URLSafeSerializer("secret")
    token = s.dumps({"k": "v"}, serializer=ReverseCodec())
    # Exactly as if the codec had been passed to the constructor:
    # a binary inner codec yields a bytes token even here.
    reference = URLSafeSerializer("secret", serializer=ReverseCodec())
    assert isinstance(token, type(reference.dumps({"k": "v"})))
    assert s.loads(token, serializer=ReverseCodec()) == {"k": "v"}


def test_dump_load_file_variants_forward_override():
    s = Serializer("secret")
    buf = io.BytesIO()
    s.dump({"x": 9}, buf, serializer=ReverseCodec())
    buf.seek(0)
    assert s.load(buf, serializer=ReverseCodec()) == {"x": 9}
