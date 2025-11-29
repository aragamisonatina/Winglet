"""installation verification script for winglet."""

import sys


def check_python_version():
    """verify python version is 3.8+."""
    print("checking python version...", end=" ")
    if sys.version_info >= (3, 8):
        print(f"✓ python {sys.version_info.major}.{sys.version_info.minor}")
        return True
    else:
        print(f"✗ python {sys.version_info.major}.{sys.version_info.minor} (requires 3.8+)")
        return False


def check_dependencies():
    """verify required packages are installed."""
    print("\nchecking dependencies...")
    
    packages = [
        ("requests", "requests"),
        ("dotenv", "python-dotenv")
    ]
    
    all_installed = True
    
    for import_name, package_name in packages:
        try:
            __import__(import_name)
            print(f"  ✓ {package_name}")
        except ImportError:
            print(f"  ✗ {package_name} (not installed)")
            all_installed = False
    
    return all_installed


def check_env_file():
    """verify .env file exists."""
    import os
    
    print("\nchecking configuration files...", end=" ")
    if os.path.exists(".env"):
        print("✓ .env file found")
        
        # check if api key is set
        with open(".env", "r") as f:
            content = f.read()
            if "your_api_key_here" in content:
                print("  ⚠️  warning: api key not configured (still set to placeholder)")
                print("  → edit .env file and add your flightaware api key")
                return False
            elif "FLIGHTAWARE_API_KEY=" in content:
                print("  ✓ api key appears to be configured")
                return True
    else:
        print("✗ .env file not found")
        print("  → copy .env.example to .env and add your api key")
        return False


def check_modules():
    """verify all winglet modules can be imported."""
    print("\nchecking winglet modules...")
    
    modules = [
        "config",
        "models",
        "api_client",
        "flight_tracker",
        "notifications",
        "main"
    ]
    
    all_loaded = True
    
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}.py")
        except Exception as e:
            print(f"  ✗ {module}.py (error: {e})")
            all_loaded = False
    
    return all_loaded


def run_verification():
    """run all verification checks."""
    print("=" * 60)
    print("winglet installation verification")
    print("=" * 60)
    print()
    
    results = []
    
    # run checks
    results.append(("python version", check_python_version()))
    results.append(("dependencies", check_dependencies()))
    results.append(("configuration", check_env_file()))
    results.append(("modules", check_modules()))
    
    # summary
    print("\n" + "=" * 60)
    print("verification summary")
    print("=" * 60)
    
    all_passed = all(result for _, result in results)
    
    for name, passed in results:
        status = "✓ passed" if passed else "✗ failed"
        print(f"{name:20s} {status}")
    
    print()
    
    if all_passed:
        print("✓ installation verified successfully!")
        print("\nnext steps:")
        print("  1. ensure api key is configured in .env")
        print("  2. run: python main.py --help")
        print("  3. read QUICKSTART.md for usage examples")
    else:
        print("✗ installation verification failed")
        print("\nplease fix issues above and run verification again")
        print("for help, see README.md or QUICKSTART.md")
    
    print()
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(run_verification())
