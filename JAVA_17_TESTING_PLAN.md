# Apache Hadoop Java 17 Testing Plan

**Status:** Ready for Execution  
**Created:** November 7, 2025  
**Prerequisites:** Phases 1-4 Complete (Build Infrastructure, JVM Configuration, Dependencies, Compilation)  
**Base Branch:** java-17-upgrade  
**Related Plan:** JAVA_17_UPGRADE_PLAN.md  
**Devin Session:** https://app.devin.ai/sessions/76eb71ef1c454c899a51731468519c3e  
**Requested By:** Brian Smitches (@bsmitches)

---

## Executive Summary

This document provides a comprehensive testing strategy for validating the Apache Hadoop Java 17 upgrade. Testing is the most critical and time-consuming phase of the upgrade, requiring systematic validation across all Hadoop subsystems (HDFS, YARN, MapReduce) and multiple testing dimensions (unit, integration, performance, regression).

**Estimated Testing Duration:** 2-3 weeks  
**Testing Philosophy:** Fail fast, test thoroughly, verify systematically

---

## Testing Environment Setup

### Prerequisites
- ✅ Java 17 installed and configured as JAVA_HOME
- ✅ Maven 3.3 or later
- ✅ Docker (for building with updated images)
- ✅ All Phases 1-4 completed and code compiles with Java 17
- ✅ Native dependencies installed (Boost, Protobuf, CMake, etc.)

### Verify Environment
```bash
# Verify Java version
java -version
# Should show: openjdk version "17.x.x"

# Verify Maven uses Java 17
mvn -version
# Java version should be 17.x.x

# Verify JAVA_HOME
echo $JAVA_HOME
# Should point to Java 17 installation

# Verify jdk17+ profile activates
cd ~/repos/hadoop
mvn help:active-profiles
# Should show jdk17+ profile as active
```

---

## Phase 5: Comprehensive Testing Strategy

### Overview
Testing is organized into 5 major categories, executed sequentially:
1. **Unit Tests** - Individual component testing
2. **Integration Tests** - Cross-component interaction testing
3. **Native Code Tests** - JNI and native library testing
4. **Scale & Performance Tests** - Load and performance validation
5. **Regression Tests** - Backward compatibility verification

---

## 1. Unit Testing

### Objective
Validate that all individual components function correctly with Java 17.

### Commands

#### 1.1 Full Unit Test Suite
```bash
cd ~/repos/hadoop
mvn clean test
```

**Expected Duration:** 2-4 hours  
**Success Criteria:** All tests pass with 0 failures, 0 errors

#### 1.2 Module-Specific Testing
Test critical modules individually for faster feedback:

```bash
# Hadoop Common (core utilities)
mvn test -pl hadoop-common-project/hadoop-common

# HDFS Client
mvn test -pl hadoop-hdfs-project/hadoop-hdfs-client

# HDFS
mvn test -pl hadoop-hdfs-project/hadoop-hdfs

# YARN Common
mvn test -pl hadoop-yarn-project/hadoop-yarn/hadoop-yarn-common

# YARN ResourceManager
mvn test -pl hadoop-yarn-project/hadoop-yarn/hadoop-yarn-server/hadoop-yarn-server-resourcemanager

# MapReduce Common
mvn test -pl hadoop-mapreduce-project/hadoop-mapreduce-client/hadoop-mapreduce-client-common

# MapReduce Core
mvn test -pl hadoop-mapreduce-project/hadoop-mapreduce-client/hadoop-mapreduce-client-core
```

### Focus Areas for Java 17

#### 1.1.1 Reflection and Serialization
**Why Critical:** Java 17 has stricter encapsulation of JDK internals.

**Test Classes to Monitor:**
- `org.apache.hadoop.conf.TestConfiguration`
- `org.apache.hadoop.io.serializer.*`
- `org.apache.hadoop.io.TestWritable`
- Any tests using reflection APIs

**What to Look For:**
- `IllegalAccessError` exceptions
- `InaccessibleObjectException` exceptions
- Serialization/deserialization failures
- Missing `--add-opens` flags

**Resolution:**
- Verify JPMS flags in `extraJavaTestArgs` (pom.xml:175-189)
- Add additional `--add-opens` flags if needed
- Update reflection code to use proper module access

#### 1.1.2 Concurrency and Threading
**Why Critical:** Java 17 includes changes to concurrent collections and thread behavior.

**Test Classes to Monitor:**
- `org.apache.hadoop.util.concurrent.*`
- `org.apache.hadoop.ipc.TestRPC*`
- `org.apache.hadoop.fs.TestFsShell*` (concurrent operations)
- Any tests with `@Timeout` annotations

**What to Look For:**
- Deadlocks or race conditions
- Thread interruption handling changes
- `ConcurrentModificationException` changes
- Different timing behavior

#### 1.1.3 I/O and Networking
**Why Critical:** Socket and I/O handling may have subtle differences.

**Test Classes to Monitor:**
- `org.apache.hadoop.net.*`
- `org.apache.hadoop.ipc.TestIPC`
- `org.apache.hadoop.fs.TestLocalFileSystem`
- `org.apache.hadoop.hdfs.TestDFSIO`

**What to Look For:**
- Socket timeout behavior
- Buffer handling differences
- Channel operations
- File descriptor management

#### 1.1.4 Security and Cryptography
**Why Critical:** Java 17 has updated crypto algorithms and security providers.

**Test Classes to Monitor:**
- `org.apache.hadoop.security.*`
- `org.apache.hadoop.crypto.*`
- `org.apache.hadoop.fs.crypto.*`
- SSL/TLS related tests

**What to Look For:**
- Cipher suite compatibility
- Key generation differences
- Certificate validation changes
- SASL authentication issues

#### 1.1.5 Native Code Integration
**Why Critical:** JNI interfaces between Java 17 and native code.

**Test Classes to Monitor:**
- `org.apache.hadoop.io.compress.*` (native compression)
- `org.apache.hadoop.io.nativeio.*`
- `org.apache.hadoop.util.NativeCodeLoader`
- `org.apache.hadoop.crypto.OpensslCipher*`

**What to Look For:**
- Native library loading failures
- JNI method signature mismatches
- Memory access violations
- UnsatisfiedLinkError exceptions

### Troubleshooting Unit Test Failures

#### Pattern 1: IllegalAccessError / InaccessibleObjectException
```
Caused by: java.lang.IllegalAccessError: class X cannot access class Y
```

**Diagnosis:**
- Missing or incorrect `--add-opens` flag
- Code accessing JDK internal APIs

**Resolution:**
1. Identify the module and package being accessed
2. Add to `extraJavaTestArgs` in pom.xml:
   ```xml
   --add-opens=java.base/package.name=ALL-UNNAMED
   ```
3. Sync with `hadoop_finalize_jpms_opts` in hadoop-functions.sh
4. Consider refactoring away from internal APIs long-term

#### Pattern 2: Changed Behavior in Java 17
```
Expected: X
Actual: Y
```

**Diagnosis:**
- Java 17 behavioral change (not a bug)
- Test assumes Java 8-specific behavior

**Resolution:**
1. Review Java 17 release notes for behavioral changes
2. Update test expectations if Java 17 behavior is correct
3. Update code if test reveals actual compatibility issue

#### Pattern 3: Performance Degradation
```
Test timeout after 30 seconds
```

**Diagnosis:**
- Different GC behavior in Java 17
- Changed timing characteristics

**Resolution:**
1. Profile with Java Flight Recorder
2. Adjust GC flags if needed
3. Increase test timeout if appropriate
4. Investigate for actual performance regression

---

## 2. Integration Testing

### Objective
Validate that components interact correctly across subsystem boundaries.

### Commands

#### 2.1 Full Integration Test Suite
```bash
cd ~/repos/hadoop
mvn clean verify
```

**Expected Duration:** 4-8 hours  
**Success Criteria:** All integration tests pass

#### 2.2 Subsystem-Specific Integration Tests

```bash
# HDFS Integration Tests
mvn verify -pl hadoop-hdfs-project/hadoop-hdfs

# YARN Integration Tests
mvn verify -pl hadoop-yarn-project/hadoop-yarn/hadoop-yarn-server/hadoop-yarn-server-tests

# MapReduce Integration Tests
mvn verify -pl hadoop-mapreduce-project/hadoop-mapreduce-client/hadoop-mapreduce-client-jobclient
```

### Critical Integration Test Scenarios

#### 2.2.1 HDFS Operations
**Test Suites:**
- MiniDFSCluster-based tests
- Read/write operations
- Block replication
- Snapshot operations
- Federation tests

**Verification Points:**
- DataNode communication with NameNode
- Block report processing
- Lease management
- Quota enforcement
- ACL handling

#### 2.2.2 YARN Resource Management
**Test Suites:**
- MiniYARNCluster-based tests
- Container allocation
- Application lifecycle
- Resource scheduling
- Node health monitoring

**Verification Points:**
- ResourceManager startup and operation
- NodeManager heartbeats
- Container execution with Java 17
- Log aggregation
- Timeline service integration

#### 2.2.3 MapReduce Job Execution
**Test Suites:**
- MiniMRCluster-based tests
- Sample job execution
- Shuffle and sort operations
- Combiner operations
- OutputFormat tests

**Verification Points:**
- Job submission and tracking
- Task execution with Java 17 runtime
- Intermediate data handling
- Job history server
- Streaming jobs

#### 2.2.4 Native Code Integration
**Test Suites:**
- Native compression codec tests
- Native crypto tests
- Native I/O tests

**Verification Points:**
- All native libraries load successfully
- JNI calls work correctly
- Native compression performance
- Native crypto operations
- No segmentation faults or crashes

---

## 3. Native Code Testing

### Objective
Ensure native libraries work correctly with Java 17 JNI.

### Prerequisites
```bash
# Verify native code compiled successfully
cd ~/repos/hadoop
mvn clean compile -Pnative

# Check native library presence
ls -la hadoop-common-project/hadoop-common/target/native/target/usr/local/lib/
ls -la hadoop-hdfs-project/hadoop-hdfs/target/native/
```

### Test Commands

#### 3.1 Native Library Loading
```bash
# Test native library detection
mvn test -pl hadoop-common-project/hadoop-common -Dtest=TestNativeCodeLoader

# Expected output: "Native library loaded successfully"
```

#### 3.2 Native Compression Codecs
```bash
# Test all native compression codecs
mvn test -pl hadoop-common-project/hadoop-common -Dtest=TestNativeCodeLoader,TestZlibCompressor,TestLz4Compressor,TestZStandardCompressor,TestSnappyCodec

# Verify each codec:
# - Loads without errors
# - Compresses data correctly
# - Decompresses data correctly
# - Matches Java implementation output
```

#### 3.3 Native Crypto
```bash
# Test OpenSSL crypto integration
mvn test -pl hadoop-common-project/hadoop-common -Dtest=TestOpensslCipher

# Verify:
# - OpenSSL library loads
# - Encryption/decryption works
# - Performance is acceptable
```

#### 3.4 Native I/O
```bash
# Test native I/O operations
mvn test -pl hadoop-common-project/hadoop-common -Dtest=TestNativeIO

# Verify:
# - POSIX operations work
# - File permissions
# - Extended attributes
```

### JNI Compatibility Checks

#### 3.4.1 JNI Header Generation
Verify that JNI headers are correctly generated for Java 17:

```bash
# Check generated headers
find hadoop-common-project/hadoop-common/target/native/javah/ -name "*.h" -ls

# Verify headers match Java 17 JNI specifications
# Look for any deprecated JNI functions
```

#### 3.4.2 Memory Management
**Critical for Java 17:**
- Java 17 has different GC behavior
- JNI local reference limits
- Global reference management

**Test Focus:**
- Long-running native operations
- Memory leak detection
- Proper cleanup of JNI references

---

## 4. Scale and Performance Testing

### Objective
Ensure Java 17 doesn't introduce performance regressions and handles scale appropriately.

### Commands

#### 4.1 Scale Profile Tests
```bash
cd ~/repos/hadoop
mvn test -Pscale

# This runs tests with larger data sets and higher concurrency
```

**Expected Duration:** 6-12 hours  
**Success Criteria:** All scale tests pass without OOM or timeouts

#### 4.2 Benchmark Tests
```bash
# Run Hadoop benchmark suite
mvn test -pl hadoop-tools/hadoop-benchmark

# Specific benchmarks
mvn test -pl hadoop-tools/hadoop-benchmark -Dtest=TestDFSIO
mvn test -pl hadoop-tools/hadoop-benchmark -Dtest=TestNNBenchmark
```

### Performance Metrics to Monitor

#### 4.2.1 Baseline Metrics (Java 8)
Before testing Java 17, establish baselines:

| Metric | Test | Java 8 Baseline | Java 17 Target |
|--------|------|-----------------|----------------|
| HDFS Write Throughput | TestDFSIO | XXX MB/s | >= 95% of baseline |
| HDFS Read Throughput | TestDFSIO | XXX MB/s | >= 95% of baseline |
| NameNode Operations/sec | TestNNBenchmark | XXX ops/s | >= 95% of baseline |
| Job Submission Latency | MR Benchmark | XXX ms | <= 105% of baseline |
| Task Execution Time | MR Benchmark | XXX s | <= 105% of baseline |

#### 4.2.2 Java 17-Specific Metrics

**GC Metrics:**
```bash
# Run with GC logging enabled
mvn test -Pscale -Dmaven.surefire.argLine="-Xlog:gc*:file=/tmp/gc.log"

# Analyze:
# - GC pause times (should be similar or better)
# - GC frequency
# - Memory usage patterns
# - Young/Old generation sizes
```

**JIT Compilation:**
```bash
# Monitor JIT compilation
mvn test -Pscale -XX:+PrintCompilation

# Look for:
# - Similar compilation patterns to Java 8
# - No unexpected deoptimizations
# - Warm-up time comparable
```

**Memory Usage:**
```bash
# Profile memory with Java Flight Recorder
mvn test -Pscale -XX:StartFlightRecording=filename=/tmp/recording.jfr

# Analyze with jmc or jfr tool:
# - Heap usage patterns
# - Allocation rates
# - Object lifetimes
```

### Performance Testing Scenarios

#### 4.3.1 HDFS Scale Tests
```bash
# Large file operations
mvn test -pl hadoop-hdfs-project/hadoop-hdfs -Dtest=TestDFSIO -Pscale

# Many small files
mvn test -pl hadoop-hdfs-project/hadoop-hdfs -Dtest=TestSmallFiles -Pscale

# Concurrent clients
mvn test -pl hadoop-hdfs-project/hadoop-hdfs -Dtest=TestConcurrentRead -Pscale
```

#### 4.3.2 YARN Scale Tests
```bash
# Many containers
mvn test -pl hadoop-yarn-project -Dtest=TestContainerAllocation -Pscale

# High application submission rate
mvn test -pl hadoop-yarn-project -Dtest=TestApplicationSubmission -Pscale
```

#### 4.3.3 MapReduce Scale Tests
```bash
# Large sort job
mvn test -pl hadoop-mapreduce-project -Dtest=TestSort -Pscale

# Many small jobs
mvn test -pl hadoop-mapreduce-project -Dtest=TestManyJobs -Pscale
```

### Performance Regression Analysis

If performance regressions are detected:

1. **Identify the regression:**
   - Which component/operation is slower?
   - By how much (percentage)?
   - Is it consistent or intermittent?

2. **Profile the difference:**
   ```bash
   # Java Flight Recorder comparison
   # Run same test on Java 8 and Java 17
   # Compare JFR recordings
   ```

3. **Common causes and solutions:**
   - **GC tuning:** Adjust G1GC or ZGC parameters
   - **JIT compilation:** Check for different inlining decisions
   - **Class loading:** Verify similar class loading patterns
   - **JPMS overhead:** Measure module system overhead

4. **Acceptable vs. unacceptable:**
   - < 5% slower: Generally acceptable (within noise)
   - 5-10% slower: Investigate and document
   - > 10% slower: Must resolve before release

---

## 5. Regression Testing

### Objective
Ensure backward compatibility and no unexpected behavior changes.

### 5.1 API Compatibility
```bash
# Run compatibility verification
mvn clean install -DskipTests
mvn verify -pl hadoop-client-modules/hadoop-client-check-invariants
```

**Verification Points:**
- No public API removals
- No signature changes in public APIs
- Consistent behavior for documented APIs

### 5.2 Configuration Compatibility
**Test Scenarios:**
1. Use Java 8 configuration files with Java 17
2. Verify all configuration properties still work
3. Check for deprecated configurations

```bash
# Test with existing configurations
mvn test -Dhadoop.conf.dir=/path/to/java8/configs
```

### 5.3 Data Format Compatibility
**Critical:** Ensure Java 17 can read data written by Java 8

**Test Scenarios:**
1. Write data with Java 8, read with Java 17
2. Sequence files compatibility
3. Avro files compatibility
4. RPC protocol compatibility

```bash
# Test data format compatibility
mvn test -pl hadoop-common-project/hadoop-common -Dtest=TestSequenceFile
mvn test -pl hadoop-common-project/hadoop-common -Dtest=TestWritable
```

### 5.4 Protocol Compatibility
**RPC Compatibility:**
```bash
# Test wire protocol compatibility
mvn test -pl hadoop-common-project/hadoop-common -Dtest=TestProtobufRpc
mvn test -pl hadoop-hdfs-project/hadoop-hdfs -Dtest=TestClientProtocol
```

**Verification Points:**
- Java 17 clients can connect to Java 8 servers
- Java 8 clients can connect to Java 17 servers (for rolling upgrades)
- No protocol version changes needed

---

## Testing Workflow

### Phase-by-Phase Execution

#### Week 1: Unit Testing
- Days 1-2: Run full unit test suite, identify failures
- Days 3-4: Fix Java 17-specific issues, retest
- Day 5: Verify all unit tests pass, document issues

#### Week 2: Integration & Native Testing
- Days 1-2: Run integration tests, identify failures
- Days 3: Native code testing and JNI verification
- Days 4-5: Fix integration issues, retest

#### Week 3: Performance & Regression Testing
- Days 1-2: Scale tests and performance benchmarking
- Days 3: Regression testing
- Days 4-5: Performance analysis and tuning

### Parallel Execution Strategy

For faster feedback, run tests in parallel:

```bash
# Terminal 1: Hadoop Common tests
mvn test -pl hadoop-common-project/hadoop-common

# Terminal 2: HDFS tests
mvn test -pl hadoop-hdfs-project/hadoop-hdfs

# Terminal 3: YARN tests
mvn test -pl hadoop-yarn-project/hadoop-yarn/hadoop-yarn-common

# Terminal 4: MapReduce tests
mvn test -pl hadoop-mapreduce-project/hadoop-mapreduce-client/hadoop-mapreduce-client-core
```

---

## Failure Tracking and Resolution

### Issue Documentation Template

For each test failure:

```markdown
### Issue #XXX: [Brief Description]

**Test:** `TestClassName.testMethodName`
**Module:** `hadoop-module-name`
**Severity:** Critical / High / Medium / Low
**Java 17 Specific:** Yes / No

**Error:**
```
[Stack trace or error message]
```

**Root Cause:**
[Analysis of why this fails on Java 17]

**Resolution:**
[How it was fixed]

**Verification:**
[How to verify the fix]
```

### Common Failure Patterns

#### Pattern 1: Module Access Violations
**Symptom:** `IllegalAccessError`, `InaccessibleObjectException`  
**Resolution:** Add `--add-opens` flags

#### Pattern 2: Removed APIs
**Symptom:** `NoSuchMethodError`, `NoClassDefFoundError`  
**Resolution:** Update code to use replacement APIs

#### Pattern 3: Behavioral Changes
**Symptom:** Test assertion failures  
**Resolution:** Update test expectations or code behavior

#### Pattern 4: Performance Issues
**Symptom:** Timeouts, slow execution  
**Resolution:** GC tuning, profiling, optimization

---

## Success Criteria

### Must Pass (Blocking Issues)
- ✅ All unit tests pass (0 failures)
- ✅ All integration tests pass (0 failures)
- ✅ All native code tests pass
- ✅ No critical performance regressions (>10%)
- ✅ No backward compatibility breaks

### Should Pass (Important)
- ✅ Scale tests complete without errors
- ✅ Performance within 5% of Java 8 baseline
- ✅ All GC configurations work correctly
- ✅ No new warnings in logs

### Nice to Have (Desirable)
- ✅ Performance improvements in some areas
- ✅ Lower GC pause times
- ✅ Reduced memory footprint
- ✅ Better throughput

---

## Test Results Documentation

### Results Template

```markdown
# Java 17 Testing Results

**Date:** YYYY-MM-DD
**Tester:** [Name]
**Environment:** [OS, CPU, Memory]
**Java Version:** [Exact Java 17 version]

## Unit Tests
- Total: XXXX
- Passed: XXXX
- Failed: XX
- Skipped: XX
- Duration: XX hours

### Failures
1. [Test name]: [Brief description]
2. [Test name]: [Brief description]

## Integration Tests
- Total: XXXX
- Passed: XXXX
- Failed: XX
- Duration: XX hours

## Performance Results
| Metric | Java 8 | Java 17 | Change |
|--------|--------|---------|--------|
| HDFS Write | XXX MB/s | XXX MB/s | +X% |
| HDFS Read | XXX MB/s | XXX MB/s | +X% |
| NN ops/s | XXX | XXX | +X% |

## Issues Found
[Link to issue tracker or list of issues]

## Conclusion
[Pass/Fail/Conditional Pass]
```

---

## CI/CD Integration

### Continuous Integration Testing

The Java 17 upgrade should integrate with existing CI/CD:

```yaml
# Example CI configuration update
jobs:
  test-java-17:
    runs-on: ubuntu-latest
    container:
      image: # Use updated Dockerfile with Java 17
    steps:
      - checkout
      - name: Unit Tests
        run: mvn test
      - name: Integration Tests
        run: mvn verify
      - name: Upload Results
        run: # Upload test results
```

### Automated Performance Tracking

Set up automated performance regression detection:

```bash
# Run benchmarks on every commit
mvn test -Pbenchmark -Dmaven.test.failure.ignore=false

# Compare against baseline
# Fail build if regression > 10%
```

---

## Appendix A: Environment Setup Scripts

### Setup Script for Ubuntu
```bash
#!/bin/bash
# setup-java17-hadoop.sh

# Install Java 17
sudo apt-get update
sudo apt-get install -y openjdk-17-jdk

# Set JAVA_HOME
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH

# Verify
java -version
javac -version

# Install Maven if needed
sudo apt-get install -y maven

# Install native dependencies
sudo apt-get install -y build-essential cmake zlib1g-dev libssl-dev
```

---

## Appendix B: Useful Commands Reference

### Quick Test Commands
```bash
# Fastest feedback: Single test class
mvn test -Dtest=TestClassName

# Test specific method
mvn test -Dtest=TestClassName#testMethod

# Run tests with increased logging
mvn test -X -Dhadoop.root.logger=DEBUG,console

# Skip flaky tests
mvn test -DfailIfNoTests=false -Dmaven.test.failure.ignore=true

# Run with custom JVM args
mvn test -DargLine="-Xmx4g -XX:+UseG1GC"
```

### Debugging Commands
```bash
# Remote debugging
mvn test -Dmaven.surefire.debug

# Heap dump on OOM
mvn test -DargLine="-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/tmp"

# Java Flight Recording
mvn test -DargLine="-XX:StartFlightRecording=duration=60s,filename=/tmp/test.jfr"
```

---

## Appendix C: Key Contacts and Resources

### Resources
- **Java 17 Migration Guide:** https://docs.oracle.com/en/java/javase/17/migrate/
- **Java 17 Release Notes:** https://www.oracle.com/java/technologies/javase/17-relnote-issues.html
- **JEP 396 (Encapsulation):** https://openjdk.org/jeps/396
- **Hadoop Documentation:** https://hadoop.apache.org/docs/current/

### Test Data Locations
- **Sample Data:** `hadoop-common-project/hadoop-common/src/test/resources/`
- **Test Configurations:** `**/src/test/resources/*.xml`
- **Native Libraries:** `target/native/`

---

**Document Version:** 1.0  
**Last Updated:** November 7, 2025  
**Status:** Ready for Phase 5 Execution
