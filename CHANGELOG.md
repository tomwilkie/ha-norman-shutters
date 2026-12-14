# Changelog

## [1.0.1](https://github.com/tomwilkie/ha-norman-shutters/compare/v1.0.0...v1.0.1) (2026-12-14)


### Bug Fixes

* **deps:** update dependency pynormanshutters to v0.1.6 ([#44](https://github.com/tomwilkie/ha-norman-shutters/issues/44)) ([501b394](https://github.com/tomwilkie/ha-norman-shutters/commit/501b394fab0e9207e9bec9e316d33adae0977d2c))

## [1.0.0](https://github.com/tomwilkie/ha-norman-shutters/compare/v1.0.0...v1.0.0) (2026-12-10)


### Features

* add Norman Hub device with hub-level controls and zombie-coordinator fix ([#14](https://github.com/tomwilkie/ha-norman-shutters/issues/14)) ([610f3f9](https://github.com/tomwilkie/ha-norman-shutters/commit/610f3f9430ddf51f4587c44d6f12a871e449fdfb)), closes [#13](https://github.com/tomwilkie/ha-norman-shutters/issues/13)


### Bug Fixes

* recover from silent session expiry causing covers to go unavailable ([#11](https://github.com/tomwilkie/ha-norman-shutters/issues/11)) ([646b100](https://github.com/tomwilkie/ha-norman-shutters/commit/646b10096503c0a5913f922295bc057ef1c0ce09))
* remove double-prefixed entity names on per-window cover and sensors ([#15](https://github.com/tomwilkie/ha-norman-shutters/issues/15)) ([#18](https://github.com/tomwilkie/ha-norman-shutters/issues/18)) ([758b900](https://github.com/tomwilkie/ha-norman-shutters/commit/758b900271b185cebfa1fa9bd1e46a4175a17e83))
* restore zeroconf autodiscovery ([#10](https://github.com/tomwilkie/ha-norman-shutters/issues/10)) ([3285134](https://github.com/tomwilkie/ha-norman-shutters/commit/3285134dbdee509ad55892e66baa9339a9fb4223))
* use correct pynormanshutters method names fullopen/fullclose ([#20](https://github.com/tomwilkie/ha-norman-shutters/issues/20)) ([574d2f3](https://github.com/tomwilkie/ha-norman-shutters/commit/574d2f3df41f2eb4860c25cd9c692930a59e09f4)), closes [#19](https://github.com/tomwilkie/ha-norman-shutters/issues/19)
* use via_device_id instead of deprecated via_device ([#21](https://github.com/tomwilkie/ha-norman-shutters/issues/21)) ([8d0fdd4](https://github.com/tomwilkie/ha-norman-shutters/commit/8d0fdd4abca10298c689023f2661467172403894))


### Continuous Integration

* release with release-please ([#33](https://github.com/tomwilkie/ha-norman-shutters/issues/33)) ([96d814f](https://github.com/tomwilkie/ha-norman-shutters/commit/96d814f1a86f1f2bed7cbae97cfddb4b2def0861))
