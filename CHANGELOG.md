# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-05-19

### Added

- `MatrixWidget` - a Django form widget that renders an editable 2D table of cells with add/remove row/column buttons and serializes the value as JSON.
- `MatrixField` - a `JSONField` subclass that ships with the widget pre-attached and validates shape, rectangularity, dimension bounds, and (optionally) numeric cell coercion.
- `RectangularMatrixValidator`, `MatrixBoundsValidator`, `NumericCellsValidator` - reusable validators for advanced callers using the widget directly.
- Vanilla-JS widget runtime (no build step) with `MutationObserver` support for Django admin inlines.
- Translatable button labels via `gettext_lazy`.
- CI matrix across Python 3.10-3.13 and Django 4.2 / 5.2.

[Unreleased]: https://github.com/kmsky/django-matrix/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/kmsky/django-matrix/releases/tag/v0.1.0
