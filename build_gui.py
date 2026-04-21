#!/usr/bin/env python3
"""Build script for yt-dlp GUI executable."""

import os
import sys
import platform
from pathlib import Path

# Add devscripts to path for utilities
sys.path.insert(0, str(Path(__file__).parent))

try:
    from PyInstaller.__main__ import run as run_pyinstaller
except ImportError:
    print("ERROR: PyInstaller is not installed.")
    print("Please install it with: pip install pyinstaller")
    sys.exit(1)

try:
    from devscripts.utils import read_version
except ImportError:
    def read_version():
        return "1.0.0"


def main():
    """Build the GUI executable."""
    # Get version
    try:
        version = read_version()
    except:
        version = "1.0.0"
    
    # Determine OS
    OS_NAME = sys.platform
    MACHINE = platform.machine().lower()
    ARCH = platform.architecture()[0][:2]
    
    if MACHINE in ('x86', 'x86_64', 'amd64', 'i386', 'i686'):
        MACHINE = 'x86' if ARCH == '32' else ''
    
    # Build options
    name = 'yt-dlp-gui'
    if OS_NAME == 'win32':
        name = f'yt-dlp-gui_{MACHINE}' if MACHINE else 'yt-dlp-gui'
        extension = '.exe'
    else:
        extension = ''
    
    final_file = f'dist/{name}{extension}'
    
    print(f'Building yt-dlp GUI v{version} for {OS_NAME} {platform.machine()}')
    print(f'Destination: {final_file}\n')
    
    # Check for icon
    icon_path = 'devscripts/logo.ico'
    if not os.path.isfile(icon_path):
        icon_path = None
        print('WARNING: Icon file not found, building without icon')
    
    # PyInstaller options
    opts = [
        f'--name={name}',
        '--onefile',
        '--windowed',  # No console window for GUI
        '--noconfirm',
        '--clean',
    ]
    
    if icon_path and OS_NAME == 'win32':
        opts.append(f'--icon={icon_path}')
    
    # Add hidden imports for PyQt6 and yt-dlp
    opts.extend([
        '--hidden-import=PyQt6',
        '--hidden-import=PyQt6.QtCore',
        '--hidden-import=PyQt6.QtGui',
        '--hidden-import=PyQt6.QtWidgets',
        '--hidden-import=yt_dlp',
        '--hidden-import=yt_dlp.extractor',
        '--hidden-import=yt_dlp.downloader',
        '--hidden-import=yt_dlp.postprocessor',
        '--hidden-import=gui',
        '--hidden-import=gui.windows',
        '--hidden-import=gui.components',
        '--hidden-import=gui.core',
    ])
    
    # Exclude unnecessary modules to reduce size and avoid hook errors
    opts.extend([
        '--exclude-module=tkinter',
        '--exclude-module=matplotlib',
        '--exclude-module=numpy',
        '--exclude-module=pandas',
        '--exclude-module=scipy',
        '--exclude-module=PIL',
        '--exclude-module=setuptools',
        '--exclude-module=pkg_resources',
    ])
    
    # Collect data files if needed
    opts.extend([
        '--collect-all=PyQt6',
    ])
    
    # Main script
    opts.append('run_gui.py')
    
    print(f'Running PyInstaller with options:')
    print(' '.join(opts))
    print()
    
    # Run PyInstaller
    run_pyinstaller(opts)
    
    # Set version info on Windows
    if OS_NAME == 'win32' and os.path.isfile(final_file):
        try:
            set_version_info(final_file, version, MACHINE)
        except Exception as e:
            print(f'WARNING: Could not set version info: {e}')
    
    print(f'\nBuild complete! Executable: {final_file}')


def version_to_list(version):
    """Convert version string to list of integers."""
    version_list = version.split('.')
    return list(map(int, version_list)) + [0] * (4 - len(version_list))


def set_version_info(exe, version, machine):
    """Set Windows version info."""
    try:
        from PyInstaller.utils.win32.versioninfo import (
            FixedFileInfo,
            StringFileInfo,
            StringStruct,
            StringTable,
            VarFileInfo,
            VarStruct,
            VSVersionInfo,
        )
        
        try:
            from PyInstaller.utils.win32.versioninfo import SetVersion
        except ImportError:
            from PyInstaller.utils.win32.versioninfo import write_version_info_to_executable as SetVersion
        
        version_list = version_to_list(version)
        suffix = machine and f'_{machine}' or ''
        
        SetVersion(exe, VSVersionInfo(
            ffi=FixedFileInfo(
                filevers=version_list,
                prodvers=version_list,
                mask=0x3F,
                flags=0x0,
                OS=0x4,
                fileType=0x1,
                subtype=0x0,
                date=(0, 0),
            ),
            kids=[
                StringFileInfo([StringTable('040904B0', [
                    StringStruct('Comments', f'yt-dlp GUI{suffix}'),
                    StringStruct('CompanyName', 'YoutubePro'),
                    StringStruct('FileDescription', f'yt-dlp GUI{suffix}'),
                    StringStruct('FileVersion', version),
                    StringStruct('InternalName', f'yt-dlp-gui{suffix}'),
                    StringStruct('OriginalFilename', f'yt-dlp-gui{suffix}.exe'),
                    StringStruct('ProductName', f'yt-dlp GUI{suffix}'),
                    StringStruct('ProductVersion', f'{version} on Python {platform.python_version()}'),
                ])]),
                VarFileInfo([VarStruct('Translation', [0, 1200])]),
            ],
        ))
    except ImportError:
        print('WARNING: Could not import PyInstaller version info utilities')


if __name__ == '__main__':
    main()

