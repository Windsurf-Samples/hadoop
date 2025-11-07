#!/usr/bin/env python3
"""
Validates Maven dependency tree for AWS SDK upgrades.

This script automates the manual verification process described in
hadoop-tools/hadoop-aws/src/site/markdown/tools/hadoop-aws/testing.md
lines 1177-1182.
"""

import subprocess
import sys
import re
import os
from pathlib import Path

EXPECTED_DEPENDENCIES = {
    'software.amazon.awssdk:bundle',
    'software.amazon.s3.analyticsaccelerator:analyticsaccelerator-s3',
    'org.wildfly.openssl:wildfly-openssl'
}

DEPENDENCY_PATTERN = r'^\[(?:\x1b\[\d+;\d+m)?INFO(?:\x1b\[m)?\]\s+[|+\\\s-]+\s+([\w.-]+):([\w.-]+):(\w+):([\w.-]+(?:-SNAPSHOT)?):(\w+)'

def run_maven_command(command, cwd):
    """Run a Maven command and return output."""
    print(f"Running: {' '.join(command)}")
    result = subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True
    )
    return result

def parse_dependency_tree(output):
    """Parse Maven dependency tree output for hadoop-aws dependencies."""
    lines = output.split('\n')
    in_hadoop_aws = False
    hadoop_aws_deps = []
    
    for line in lines:
        if 'org.apache.hadoop:hadoop-aws:jar' in line:
            in_hadoop_aws = True
            continue
        
        if in_hadoop_aws and re.search(r'^\[(?:\x1b\[\d+;\d+m)?INFO(?:\x1b\[m)?\]\s+\+-', line) and 'org.apache.hadoop:hadoop-aws' not in line:
            in_hadoop_aws = False
        
        if in_hadoop_aws:
            match = re.match(DEPENDENCY_PATTERN, line)
            if match and re.search(r'\|\s+[+\\]-', line):
                group_id = match.group(1)
                artifact_id = match.group(2)
                dep_type = match.group(3)
                version = match.group(4)
                scope = match.group(5)
                
                hadoop_aws_deps.append({
                    'artifact': f'{group_id}:{artifact_id}',
                    'type': dep_type,
                    'version': version,
                    'scope': scope,
                    'line': line
                })
    
    return hadoop_aws_deps

def validate_dependencies(dependencies):
    """Validate that dependencies match expected structure."""
    found_artifacts = {dep['artifact'] for dep in dependencies}
    
    unexpected = found_artifacts - EXPECTED_DEPENDENCIES
    missing = EXPECTED_DEPENDENCIES - found_artifacts
    
    return unexpected, missing

def main():
    """Main validation logic."""
    script_dir = Path(__file__).parent.absolute()
    repo_root = script_dir.parent.parent.parent
    cloud_storage_dir = repo_root / 'hadoop-cloud-storage-project' / 'hadoop-cloud-storage'
    
    if not cloud_storage_dir.exists():
        print(f"ERROR: Cloud storage directory not found: {cloud_storage_dir}")
        return 1
    
    print("=" * 70)
    print("AWS SDK Dependency Tree Validation")
    print("=" * 70)
    print()
    
    print("Step 1: Installing artifacts...")
    install_result = run_maven_command(
        ['mvn', 'install', '-DskipTests', '-pl', 'hadoop-tools/hadoop-aws'],
        cwd=repo_root
    )
    
    if install_result.returncode != 0:
        print("ERROR: mvn install failed")
        print(install_result.stderr)
        return 1
    
    print("✓ Artifacts installed successfully")
    print()
    
    print("Step 2: Generating dependency tree...")
    tree_result = run_maven_command(
        ['mvn', 'dependency:tree', '-Dverbose'],
        cwd=cloud_storage_dir
    )
    
    if tree_result.returncode != 0:
        print("ERROR: mvn dependency:tree failed")
        print(tree_result.stderr)
        return 1
    
    output_file = cloud_storage_dir / 'target' / 'dependencies.txt'
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(tree_result.stdout)
    print(f"✓ Dependency tree saved to: {output_file}")
    print()
    
    print("Step 3: Validating hadoop-aws dependencies...")
    dependencies = parse_dependency_tree(tree_result.stdout)
    
    print(f"Found {len(dependencies)} direct dependencies for hadoop-aws:")
    for dep in dependencies:
        print(f"  - {dep['artifact']}:{dep['type']}:{dep['version']} ({dep['scope']})")
    print()
    
    unexpected, missing = validate_dependencies(dependencies)
    
    if unexpected:
        print("✗ VALIDATION FAILED: Unexpected dependencies found!")
        print("  The following artifacts should NOT be direct dependencies:")
        for artifact in unexpected:
            print(f"    - {artifact}")
        print()
        return 1
    
    if missing:
        print("✗ VALIDATION FAILED: Expected dependencies missing!")
        print("  The following artifacts are expected but not found:")
        for artifact in missing:
            print(f"    - {artifact}")
        print()
        return 1
    
    print("✓ VALIDATION PASSED: All dependencies are correct!")
    print()
    print("Expected structure confirmed:")
    print("  hadoop-aws")
    print("    ├── software.amazon.awssdk:bundle")
    print("    └── org.wildfly.openssl:wildfly-openssl")
    print()
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
