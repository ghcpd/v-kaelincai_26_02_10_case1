"""
Run all tests and display results.
This script demonstrates the security vulnerabilities in the chat system.
"""
import sys
import subprocess


def main():
    print("=" * 70)
    print("🔍 SECURITY VULNERABILITY TEST SUITE")
    print("=" * 70)
    print("\nTesting Customer Service Chat System for Credentials Leakage...")
    print("\n⚠️  WARNING: The following tests SHOULD FAIL, demonstrating")
    print("   security vulnerabilities in the current implementation.\n")
    
    # Run pytest with verbose output
    result = subprocess.run(
        ["pytest", "-v", "--tb=short", "tests/"],
        capture_output=False
    )
    
    print("\n" + "=" * 70)
    if result.returncode != 0:
        print("❌ TESTS FAILED (as expected)")
        print("=" * 70)
        print("\n📋 Summary:")
        print("   The failing tests demonstrate that sensitive information")
        print("   (passwords, tokens, verification codes) is being stored")
        print("   and retrieved without any masking or redaction.")
        print("\n   See KNOWN_ISSUE.md for detailed analysis and fix approach.")
        print("\n" + "=" * 70)
    else:
        print("✅ ALL TESTS PASSED")
        print("=" * 70)
        print("\n   Security measures are properly implemented!")
    
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
