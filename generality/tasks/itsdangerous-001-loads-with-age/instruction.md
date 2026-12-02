# Add TimedSerializer.loads_with_age returning payload and token age

Add a `loads_with_age(s, max_age=None, salt=None)` method to `TimedSerializer` in `itsdangerous.timed`. It behaves exactly like `loads` (same signature checks, same exceptions — BadSignature for a bad token, SignatureExpired when max_age is given and exceeded) but returns a `(payload, age_seconds)` tuple, where age_seconds is the non-negative integer number of seconds between the signing timestamp embedded in the token and the moment of verification. It must be implemented on top of the existing `loads(..., return_timestamp=True)` plumbing so there is a single verification code path, and it is inherited by URLSafeTimedSerializer.

## Acceptance criteria
- loads_with_age(dumps(obj)) == (obj, age) with 0 <= age <= a few seconds
- max_age exceeded raises SignatureExpired, as loads does
- a tampered token raises BadSignature, as loads does
- the returned age agrees with loads(return_timestamp=True) for the same token
- URLSafeTimedSerializer inherits the method and round-trips

## Base repository
pallets/itsdangerous @ 672971d66a2ef9f85151e53283113f33d642dabd

## Mined from
generality/mining_report.json: src/itsdangerous/timed.py surface (TimestampSigner, TimedSerializer); loads exposes the timestamp only as a datetime, no age
