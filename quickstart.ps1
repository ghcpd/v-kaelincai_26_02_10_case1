# Quick Start Script for Windows
# Installs dependencies and runs tests

Write-Host "=" -NoNewline; Write-Host ("=" * 69)
Write-Host "Customer Service Chat System - Security Demo"
Write-Host "=" -NoNewline; Write-Host ("=" * 69)
Write-Host ""

# Check Python version
Write-Host "Checking Python version..."
$pythonVersion = python --version 2>&1
Write-Host "  Found: $pythonVersion"
Write-Host ""

# Install dependencies
Write-Host "Installing dependencies..."
Write-Host "  Running: pip install -r requirements.txt"
pip install -r requirements.txt
Write-Host ""

# Run tests
Write-Host "Running security vulnerability tests..."
Write-Host ""
python run_tests.py

Write-Host ""
Write-Host "=" -NoNewline; Write-Host ("=" * 69)
Write-Host "Setup and test execution complete!"
Write-Host "=" -NoNewline; Write-Host ("=" * 69)
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Review the test failures above"
Write-Host "  2. Check README.md for detailed explanation"
Write-Host "  3. Read KNOWN_ISSUE.md for fix approach"
Write-Host "  4. Explore src/ directory to see vulnerable code"
Write-Host ""
