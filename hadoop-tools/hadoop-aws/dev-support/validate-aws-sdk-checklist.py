#!/usr/bin/env python3
"""
Automates validation checklist for AWS SDK upgrades.

This script runs through the automatable steps from the manual checklist
in hadoop-tools/hadoop-aws/src/site/markdown/tools/hadoop-aws/testing.md
lines 1147-1186.
"""

import subprocess
import sys
import re
from pathlib import Path
from xml.etree import ElementTree as ET

def run_command(command, cwd=None, capture=True):
    """Run a shell command and return result."""
    if capture:
        result = subprocess.run(
            command,
            cwd=cwd,
            shell=isinstance(command, str),
            capture_output=True,
            text=True
        )
    else:
        result = subprocess.run(
            command,
            cwd=cwd,
            shell=isinstance(command, str)
        )
    return result

def check_sdk_version_updated(repo_root):
    """Check if AWS SDK version has been updated in parent POM."""
    pom_file = repo_root / 'hadoop-project' / 'pom.xml'
    
    try:
        tree = ET.parse(pom_file)
        root = tree.getroot()
        
        ns = {'maven': 'http://maven.apache.org/POM/4.0.0'}
        version_elem = root.find('.//maven:aws-java-sdk-v2.version', ns)
        
        if version_elem is None:
            for prop in root.iter('properties'):
                for child in prop:
                    if child.tag.endswith('aws-java-sdk-v2.version'):
                        version_elem = child
                        break
        
        if version_elem is not None:
            version = version_elem.text
            print(f"  Current AWS SDK v2 version: {version}")
            return True, version
        else:
            return False, None
    except Exception as e:
        return False, str(e)

def run_dependency_tree_validation(script_dir):
    """Run the dependency tree validation script."""
    script_path = script_dir / 'validate-aws-sdk-dependencies.py'
    
    if not script_path.exists():
        return False, "Script not found"
    
    result = run_command(['python3', str(script_path)])
    return result.returncode == 0, result.stdout + result.stderr

def run_test_awsv2sdk(repo_root):
    """Run TestAWSV2SDK test."""
    result = run_command(
        ['mvn', 'test', '-pl', 'hadoop-tools/hadoop-aws', 
         '-Dtest=TestAWSV2SDK', '-DfailIfNoTests=false'],
        cwd=repo_root
    )
    
    if result.returncode == 0:
        return True, "Test passed"
    else:
        if 'Unshaded Classes Found' in result.stdout:
            return False, "Unshaded classes detected"
        return False, "Test failed"

def main():
    """Main validation logic."""
    script_dir = Path(__file__).parent.absolute()
    repo_root = script_dir.parent.parent.parent
    
    print("=" * 70)
    print("AWS SDK Upgrade Validation Checklist")
    print("=" * 70)
    print()
    print("This tool automates validation steps from the manual checklist.")
    print("Some steps still require manual verification (noted below).")
    print()
    
    results = []
    
    print("[1/5] Checking SDK version in parent POM...")
    success, info = check_sdk_version_updated(repo_root)
    results.append(('SDK Version Check', success, info))
    if success:
        print(f"  ✓ {info}")
    else:
        print(f"  ✗ Failed to check version")
    print()
    
    print("[2/5] Checking NOTICE.txt and LICENSE.binary updates...")
    print("  ⚠ MANUAL CHECK REQUIRED")
    print("    Verify AWS SDK version is updated in:")
    print("    - NOTICE.txt")
    print("    - LICENSE.binary")
    results.append(('NOTICE/LICENSE Updates', None, 'Manual check required'))
    print()
    
    print("[3/5] Running dependency tree validation...")
    success, output = run_dependency_tree_validation(script_dir)
    results.append(('Dependency Tree Validation', success, 'See output above'))
    if success:
        print("  ✓ Dependency tree validation passed")
    else:
        print("  ✗ Dependency tree validation failed")
        print(output)
    print()
    
    print("[4/5] Running TestAWSV2SDK for unshaded classes...")
    success, info = run_test_awsv2sdk(repo_root)
    results.append(('TestAWSV2SDK', success, info))
    if success:
        print(f"  ✓ {info}")
    else:
        print(f"  ✗ {info}")
    print()
    
    print("[5/5] Integration test execution...")
    print("  ⚠ MANUAL CHECK REQUIRED")
    print("    Run the full test suite as documented:")
    print("    - mvn test -pl hadoop-tools/hadoop-aws")
    print("    - mvn verify -pl hadoop-tools/hadoop-aws -Pscale")
    print("    - Test with encryption: fs.s3a.encryption.algorithm=CSE-KMS")
    results.append(('Integration Tests', None, 'Manual check required'))
    print()
    
    print("=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, success, _ in results if success is True)
    failed = sum(1 for _, success, _ in results if success is False)
    manual = sum(1 for _, success, _ in results if success is None)
    
    for name, success, info in results:
        if success is True:
            print(f"✓ {name}: PASSED")
        elif success is False:
            print(f"✗ {name}: FAILED - {info}")
        else:
            print(f"⚠ {name}: {info}")
    
    print()
    print(f"Results: {passed} passed, {failed} failed, {manual} manual checks required")
    print()
    
    if failed > 0:
        print("⚠ VALIDATION INCOMPLETE: Fix failures before proceeding")
        return 1
    elif manual > 0:
        print("⚠ VALIDATION INCOMPLETE: Manual checks still required")
        print("  Review the checklist above and complete manual verification steps")
        return 0
    else:
        print("✓ ALL AUTOMATED CHECKS PASSED")
        return 0

if __name__ == '__main__':
    sys.exit(main())
