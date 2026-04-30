#!/usr/bin/env python3
"""
Login to Hugging Face without using the CLI.
Alternative to: huggingface-cli login
"""

from huggingface_hub import login
import getpass


def huggingface_login():
    """Login to Hugging Face using Python."""
    print("=" * 60)
    print("Hugging Face Login")
    print("=" * 60)
    print()
    print("To get your access token:")
    print("1. Go to: https://huggingface.co/settings/tokens")
    print("2. Click 'New token'")
    print("3. Name it: 'CISLR-Access'")
    print("4. Type: Read")
    print("5. Copy the token (starts with 'hf_...')")
    print()

    token = getpass.getpass("Paste your Hugging Face token: ")

    if not token:
        print("❌ No token provided")
        return False

    try:
        print("\n🔐 Logging in...")
        login(token=token, add_to_git_credential=True)
        print("✅ Successfully logged in to Hugging Face!")
        print()
        print("You can now download the CISLR dataset:")
        print("  python3 scripts/download_cislr_dataset.py")
        return True
    except Exception as e:
        print(f"❌ Login failed: {e}")
        print()
        print("Please check:")
        print("  - Token is correct (starts with 'hf_')")
        print("  - Token has 'read' permissions")
        print("  - You have internet connection")
        return False


if __name__ == '__main__':
    huggingface_login()
