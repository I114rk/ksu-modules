# KernelSU modules

Each module has its own directory. Every release keeps its own immutable source directory and installable archive.

## Modules

- [`bootanimation-fix/`](bootanimation-fix/) — replaces the Xiaomi boot animation through a KernelSU system overlay.

## Version layout

```text
bootanimation-fix/
├── source-v1.1/                 # sources used for release 1.1
├── module/bootanim-fix-ksu-v1.1.zip
├── source-v1.2/                 # Xiaomi bootanimation-back.zip target
├── module/bootanim-fix-ksu-v1.2.zip
├── source-v1.3/                 # adds HyperOS theme path fallback
├── module/bootanim-fix-ksu-v1.3.zip
├── source-v1.4/                 # front-screen product/media/bootanimation.zip
├── module/bootanim-fix-ksu-v1.4.zip
├── source-v1.5/                 # frames resized to device resolution 1440x3200
└── module/bootanim-fix-ksu-v1.5.zip
```

Never overwrite an existing `source-vX.Y` directory or release archive. Copy the previous source directory for the next version, update `module/module.prop` (`version` and `versionCode`), build and store the new archive beside the previous one.

To rebuild a source version:

```text
python -I bootanimation-fix/source-v1.5/build.py
```

The source build script creates the KernelSU overlay and validates both ZIP archives. The installable archive is in the module's `module/` directory.
