# Add per-call payload serializer override to Serializer.dumps/loads

Add an optional `serializer` keyword argument to `Serializer.dumps`, `Serializer.dump`, `Serializer.loads` and `Serializer.load` in `itsdangerous.serializer`. When given, that payload serializer (an object with dumps/loads, like the one accepted by the constructor) is used for that single call instead of the instance's serializer; the instance's own serializer is unchanged afterwards. This makes the override that `load_payload` already supports reachable from the public API. The override must compose with subclasses that wrap the payload (URLSafeSerializer's base64/compression transport still applies, with the override as the inner payload codec). The override must behave exactly as if the codec had been passed to the constructor for that one call, including the text/binary behaviour of dumps (a binary codec yields a bytes token, including through URLSafeSerializer, matching the constructor path with the same codec).

## Acceptance criteria
- dumps(obj, serializer=codec) then loads(token, serializer=codec) round-trips through the custom codec
- loading an override-codec token without the override raises BadPayload (default codec cannot read it)
- the instance serializer is unchanged after an override call (default dumps/loads still work)
- a text codec yields a str token, a binary codec yields a bytes token, from the plain Serializer
- URLSafeSerializer honours the override as its inner payload codec
- dump/load file variants forward the override

## Base repository
pallets/itsdangerous @ 672971d66a2ef9f85151e53283113f33d642dabd

## Mined from
generality/mining_report.json: src/itsdangerous/serializer.py surface (Serializer); load_payload accepts a serializer override that loads/dumps never expose
