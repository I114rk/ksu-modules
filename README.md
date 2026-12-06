# KernelSU modules

Each module has its own directory containing `sources/` and the installable module ZIP.

## Modules

- [`bootanimation-fix/`](bootanimation-fix/) — replaces the Xiaomi boot animation through a KernelSU system overlay.

## Build

Run the module's source build script from the repository root:

```text
python -I bootanimation-fix/sources/build.py
```

The source script expects the original project layout when used for rebuilding. The ready-to-install archive is included in each module directory.
