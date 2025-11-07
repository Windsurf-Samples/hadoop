# AWS SDK Upgrade Validation Tools

This directory contains automation tools for validating AWS SDK upgrades in the hadoop-aws module.

## Overview

When upgrading the AWS SDK, there are several manual validation steps documented in 
[testing.md](../src/site/markdown/tools/hadoop-aws/testing.md) (lines 1147-1186). 
These tools automate the key validation steps to make the process more reliable and efficient.

## Tools

### 1. Dependency Tree Validator (`validate-aws-sdk-dependencies.py`)

Validates that the Maven dependency tree for hadoop-aws contains only the expected direct dependencies.

**What it does:**
- Runs `mvn install` to ensure artifacts are available
- Executes `mvn dependency:tree -Dverbose` in the hadoop-cloud-storage module
- Parses the output to identify direct dependencies of hadoop-aws
- Validates that only the following dependencies are present:
  - `software.amazon.awssdk:bundle` (the AWS SDK v2)
  - `org.wildfly.openssl:wildfly-openssl` (OpenSSL integration)
- Fails if any unexpected dependencies are found

**Usage:**
```bash
cd hadoop-tools/hadoop-aws/dev-support
python3 validate-aws-sdk-dependencies.py
```

**Exit codes:**
- 0: Validation passed
- 1: Validation failed (unexpected or missing dependencies)

**Output location:**
The full dependency tree is saved to:
`hadoop-cloud-storage-project/hadoop-cloud-storage/target/dependencies.txt`

### 2. Checklist Automation Tool (`validate-aws-sdk-checklist.py`)

Runs through the automatable steps from the AWS SDK upgrade checklist.

**What it does:**
- Checks SDK version in parent POM (hadoop-project/pom.xml)
- Flags NOTICE.txt and LICENSE.binary for manual review
- Runs dependency tree validation (using tool #1)
- Runs TestAWSV2SDK to check for unshaded classes
- Provides a summary report of all checks

**Usage:**
```bash
cd hadoop-tools/hadoop-aws/dev-support
python3 validate-aws-sdk-checklist.py
```

**Exit codes:**
- 0: All automated checks passed (manual checks may still be required)
- 1: One or more automated checks failed

### 3. Enhanced TestAWSV2SDK

The test class `TestAWSV2SDK` has been enhanced to fail when unshaded classes are detected,
rather than just logging warnings.

**What it does:**
- Scans the AWS SDK v2 bundle JAR on the classpath
- Identifies any classes that don't start with `software/amazon/` (unshaded classes)
- **Fails the test** if any unshaded classes are found
- Provides clear error messages listing the unshaded classes

**Usage:**
```bash
cd hadoop-tools/hadoop-aws
mvn test -Dtest=TestAWSV2SDK
```

## Complete Validation Workflow

When upgrading the AWS SDK, follow this workflow:

### Before Starting
1. Read the complete manual checklist in [testing.md](../src/site/markdown/tools/hadoop-aws/testing.md) lines 1147-1186
2. Create a JIRA for the SDK update
3. Create a feature branch for your changes

### During Upgrade
1. Update `aws-java-sdk-v2.version` in `hadoop-project/pom.xml`
2. Update AWS SDK version in `NOTICE.txt` and `LICENSE.binary`
3. Run the checklist automation tool:
   ```bash
   python3 validate-aws-sdk-checklist.py
   ```
4. Address any failures reported by the tool
5. Run the full test suite:
   ```bash
   cd hadoop-tools/hadoop-aws
   mvn clean verify
   mvn verify -Pscale  # if scale tests are configured
   ```
6. Run tests with client-side encryption:
   ```bash
   mvn verify -Dfs.s3a.encryption.algorithm=CSE-KMS -Dfs.s3a.encryption.key=<your-kms-key>
   ```
7. Create site documentation:
   ```bash
   mvn site -DskipTests
   ```
8. Review all failsafe reports in `target/failsafe-reports/`

### Final Validation
1. Run dependency tree validator one more time:
   ```bash
   python3 validate-aws-sdk-dependencies.py
   ```
2. Ensure TestAWSV2SDK passes:
   ```bash
   mvn test -Dtest=TestAWSV2SDK
   ```
3. Perform command-line regression testing as documented in testing.md
4. Test with any third-party S3-compatible endpoints you have access to

### Manual Steps Still Required

The automation tools do not cover these steps (must be done manually):
- Creating Access Points and testing with them
- Running ILoadTest* load tests
- Performance regression testing
- Testing with specific regions and encryption settings
- Proxy environment testing
- Third-party endpoint testing
- CloudStore integration testing

## Requirements

- Python 3.6 or later
- Maven 3.x
- Access to the complete Hadoop source tree
- For full integration testing: AWS credentials and S3 bucket access

## Troubleshooting

**"mvn install failed"**
- Ensure you're in the correct directory
- Check that all dependencies are available
- Try running `mvn clean install -DskipTests` from repository root first

**"Dependency tree validation failed - unexpected dependencies"**
- Review the dependency tree output in `target/dependencies.txt`
- Check if the AWS SDK version was updated correctly
- Verify no new transitive dependencies were introduced

**"TestAWSV2SDK failed - unshaded classes detected"**
- Check the test output for the list of unshaded classes
- This may indicate an issue with the AWS SDK bundle
- Review the AWS SDK release notes for changes in packaging

## References

- Full manual checklist: [testing.md](../src/site/markdown/tools/hadoop-aws/testing.md) lines 1147-1186
- AWS SDK upgrade guide: [aws_sdk_upgrade.md](../src/site/markdown/tools/hadoop-aws/aws_sdk_upgrade.md)
- TestAWSV2SDK: [TestAWSV2SDK.java](../src/test/java/org/apache/hadoop/fs/sdk/TestAWSV2SDK.java)
