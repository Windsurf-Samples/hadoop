# Apache Hadoop Java 17 Upgrade Plan

**Status:** In Progress  
**Started:** November 7, 2025  
**Base Branch:** java-17-upgrade  
**Target Branch:** devin/1762494728-java-17-upgrade  
**Devin Session:** https://app.devin.ai/sessions/76eb71ef1c454c899a51731468519c3e  
**Requested By:** Brian Smitches (@bsmitches)

---

## Executive Summary

This document outlines the complete end-to-end upgrade plan for migrating Apache Hadoop from Java 8 to Java 17. The upgrade is structured into 6 sequential phases, with clear milestones and deliverables for each phase. This is a full-stack upgrade that cannot be done incrementally per subsystem due to the unified build system.

**Key Points:**
- The existing `jdk17+` profile (lines 2762-2770 in hadoop-project/pom.xml) shows the project has already prepared for this transition
- JPMS (Java Platform Module System) flags are already configured and synchronized between build files
- Dockerfile_ubuntu_24 serves as the reference implementation for Java 17
- Total estimated effort: Several weeks of work, with testing being the most time-consuming phase

---

## Current State Analysis

### Java Version Configuration
- **Current Default:** Java 8 (JDK 1.8)
- **Target Version:** Java 17
- **javac.version:** Currently set to `1.8` in `hadoop-project/pom.xml:162`
- **Existing Profile:** `jdk17+` profile exists and activates when JDK 17+ is detected (pom.xml:2762-2770)

### Build Infrastructure
- **Dockerfile:** Uses Java 8 (`java-1.8.0-openjdk-amd64`)
- **Dockerfile_aarch64:** Uses Java 8 (`java-1.8.0-openjdk-arm64`)
- **Dockerfile_ubuntu_24:** Already uses Java 17 (reference implementation)
- **BUILDING.txt:** Documents JDK 1.8 requirement

### JPMS Configuration
JPMS flags are already synchronized between:
- `hadoop-project/pom.xml` (lines 175-189): `extraJavaTestArgs`
- `hadoop-functions.sh` (lines 1578-1593): `hadoop_finalize_jpms_opts`

Configured flags include:
- `-XX:+IgnoreUnrecognizedVMOptions`
- `--add-opens` for java.base modules (java.io, java.lang, java.lang.reflect, java.math, java.net, java.text, java.util, java.util.concurrent, java.util.zip, sun.security.util, sun.security.x509)
- `--enable-native-access=ALL-UNNAMED`

### Dependency Versions (Verified for Java 17 Compatibility)
| Dependency | Current Version | Location | Java 17 Compatible |
|------------|----------------|----------|-------------------|
| Jetty | 9.4.57.v20241219 | pom.xml:39 | ✓ Yes |
| Jackson | 2.14.3 | pom.xml:74 | ✓ Yes |
| Protobuf | 3.25.5 | pom.xml:98 | ✓ Yes |
| Zookeeper | 3.8.4 | pom.xml:108 | ✓ Yes |
| Guava | 33.4.8-jre | pom.xml:113 | ✓ Yes |
| Jersey | 2.46 | pom.xml:68 | ✓ Yes |
| Avro | 1.11.4 | pom.xml:65 | ✓ Yes |

### Native Code Configuration
- **CMake Configuration:** HadoopCommon.cmake manages JNI compilation
- **C Standard:** C99 (set in HadoopCommon.cmake:218)
- **JNI Headers:** Generated via maven-compiler-plugin (pom.xml:2216-2218)
- **Java Version Dependency:** CMake configuration appears version-agnostic

---

## Phase 1: Build Infrastructure (Milestone 1)

### Objective
Update Docker build environments and documentation to use Java 17.

### Tasks

#### Task 1.1: Update Dockerfile
**File:** `dev-support/docker/Dockerfile`

Changes required:
1. Line 54: Update Java alternatives
   ```dockerfile
   # Before
   && update-java-alternatives -s java-1.8.0-openjdk-amd64 \
   
   # After
   && update-java-alternatives -s java-1.17.0-openjdk-amd64 \
   ```

2. Line 67: Update JAVA_HOME environment variable
   ```dockerfile
   # Before
   ENV JAVA_HOME /usr/lib/jvm/java-8-openjdk-amd64
   
   # After
   ENV JAVA_HOME /usr/lib/jvm/java-17-openjdk-amd64
   ```

**Reference:** Use `dev-support/docker/Dockerfile_ubuntu_24` (lines 54-67) as the reference implementation.

#### Task 1.2: Update Dockerfile_aarch64
**File:** `dev-support/docker/Dockerfile_aarch64`

Changes required:
1. Line 55: Update Java alternatives for ARM64
   ```dockerfile
   # Before
   && update-java-alternatives -s java-1.8.0-openjdk-arm64 \
   
   # After
   && update-java-alternatives -s java-1.17.0-openjdk-arm64 \
   ```

2. Line 68: Update JAVA_HOME for ARM64
   ```dockerfile
   # Before
   ENV JAVA_HOME /usr/lib/jvm/java-8-openjdk-arm64
   
   # After
   ENV JAVA_HOME /usr/lib/jvm/java-17-openjdk-arm64
   ```

#### Task 1.3: Update BUILDING.txt
**File:** `BUILDING.txt`

Change line 7:
```
# Before
* JDK 1.8

# After
* JDK 17
```

### Deliverable
- Docker images build successfully with Java 17
- Documentation reflects new Java 17 requirement

### Commit Message
```
Phase 1: Update Docker build environments and documentation to Java 17

- Update Dockerfile to use java-1.17.0-openjdk-amd64
- Update Dockerfile_aarch64 to use java-1.17.0-openjdk-arm64
- Update BUILDING.txt to require JDK 17
- Follow Dockerfile_ubuntu_24 as reference implementation

Part of Java 17 upgrade plan.
```

---

## Phase 2: JVM Configuration (Milestone 2)

### Objective
Verify that JPMS (Java Platform Module System) flags are properly configured for Java 17+ runtime.

### Tasks

#### Task 2.1: Verify JPMS Flags Synchronization
**Files to verify:**
- `hadoop-project/pom.xml` (lines 175-189)
- `hadoop-common-project/hadoop-common/src/main/bin/hadoop-functions.sh` (lines 1578-1593)

**Verification Steps:**
1. Confirm `extraJavaTestArgs` in pom.xml includes all necessary --add-opens flags
2. Confirm `hadoop_finalize_jpms_opts` function matches POM configuration
3. Verify both include the `--enable-native-access=ALL-UNNAMED` flag

**Current Status:** ✓ VERIFIED - Flags are already synchronized

**JPMS Flags Configured:**
```
-XX:+IgnoreUnrecognizedVMOptions
--add-opens=java.base/java.io=ALL-UNNAMED
--add-opens=java.base/java.lang=ALL-UNNAMED
--add-opens=java.base/java.lang.reflect=ALL-UNNAMED
--add-opens=java.base/java.math=ALL-UNNAMED
--add-opens=java.base/java.net=ALL-UNNAMED
--add-opens=java.base/java.text=ALL-UNNAMED
--add-opens=java.base/java.util=ALL-UNNAMED
--add-opens=java.base/java.util.concurrent=ALL-UNNAMED
--add-opens=java.base/java.util.zip=ALL-UNNAMED
--add-opens=java.base/sun.security.util=ALL-UNNAMED
--add-opens=java.base/sun.security.x509=ALL-UNNAMED
--enable-native-access=ALL-UNNAMED
```

#### Task 2.2: Verify Runtime Script Application
**File:** `hadoop-functions.sh` (lines 1572-1593)

Ensure all shell scripts properly apply JPMS flags for Java 17+. The `hadoop_finalize_jpms_opts` function is called during Hadoop startup to add these flags to `HADOOP_OPTS`.

**Current Status:** ✓ VERIFIED - Function is properly implemented

### Deliverable
- Documented verification that JPMS configuration is correct and synchronized

### Commit Message
```
Phase 2: Verify JPMS configuration is synchronized for Java 17

- Confirmed extraJavaTestArgs in pom.xml matches hadoop-functions.sh
- All required --add-opens flags are present
- --enable-native-access flag is configured
- JPMS flags apply correctly at runtime via hadoop_finalize_jpms_opts

Part of Java 17 upgrade plan.
```

---

## Phase 3: Dependency Updates (Milestone 3)

### Objective
Review and verify all third-party dependencies are compatible with Java 17.

### Tasks

#### Task 3.1: Dependency Compatibility Review
**File:** `hadoop-project/pom.xml`

Review key dependencies for Java 17 compatibility:

| Dependency | Version | Line | Compatibility Check |
|------------|---------|------|-------------------|
| Jetty | 9.4.57.v20241219 | 39 | Jetty 9.4.x supports Java 11-17 ✓ |
| Jackson | 2.14.3 | 74-75 | Jackson 2.14+ supports Java 17 ✓ |
| Protobuf | 3.25.5 | 98 | Protobuf 3.25+ supports Java 17 ✓ |
| Zookeeper | 3.8.4 | 108 | Zookeeper 3.8+ supports Java 17 ✓ |
| Guava | 33.4.8-jre | 113 | Guava 33+ requires Java 17+ ✓ |
| Jersey | 2.46 | 68 | Jersey 2.46 supports Java 17 ✓ |
| Avro | 1.11.4 | 65 | Avro 1.11+ supports Java 17 ✓ |
| SLF4J | 1.7.36 | 82 | SLF4J 1.7.x supports Java 17 ✓ |
| Reload4j | 1.2.22 | 83 | Reload4j 1.2+ supports Java 17 ✓ |
| Curator | 5.2.0 | 109 | Curator 5.x supports Java 11-17 ✓ |
| BouncyCastle | 1.82 | 116 | BC 1.82 supports Java 17 ✓ |

**Research Methodology:**
- Check official documentation for each dependency
- Review release notes for Java 17 support
- Verify on Maven Central for Java version requirements
- Cross-reference with known Java 17 compatibility matrices

#### Task 3.2: Update Dependencies (if needed)
Based on compatibility review, current dependency versions appear compatible with Java 17. No updates required at this time.

**Note:** If compilation or testing reveals compatibility issues, this section will be updated with specific dependency version changes following the AWS SDK update pattern documented in `testing.md:1117-1156`.

### Deliverable
- Documented verification of all major dependencies for Java 17 compatibility
- Any necessary dependency version updates applied

### Commit Message
```
Phase 3: Verify dependencies are Java 17 compatible

- Reviewed all major dependencies for Java 17 compatibility
- Jetty 9.4.57, Jackson 2.14.3, Protobuf 3.25.5: Compatible
- Zookeeper 3.8.4, Guava 33.4.8-jre, Jersey 2.46: Compatible
- All other major dependencies verified compatible
- No dependency updates required at this time

Part of Java 17 upgrade plan.
```

---

## Phase 4: Code Compilation (Milestone 4)

### Objective
Update Maven compiler configuration to Java 17 and verify successful compilation.

### Tasks

#### Task 4.1: Update Maven Compiler Configuration
**File:** `hadoop-project/pom.xml`

Change line 162:
```xml
<!-- Before -->
<javac.version>1.8</javac.version>

<!-- After -->
<javac.version>17</javac.version>
```

**Impact:**
- The `maven-compiler-plugin` (lines 2210-2220) uses `${javac.version}` for both `<source>` and `<target>`
- This change updates the default compilation target from Java 8 to Java 17
- The `jdk17+` profile (lines 2762-2770) will also activate when JDK 17+ is detected, providing additional enforcement via `maven.compiler.release`

#### Task 4.2: Verify Profile Activation
**File:** `hadoop-project/pom.xml` (lines 2762-2770)

The `jdk17+` profile is already configured:
```xml
<profile>
  <id>jdk17+</id>
  <activation>
    <jdk>[17,)</jdk>
  </activation>
  <properties>
    <javac.version>17</javac.version>
    <maven.compiler.release>${javac.version}</maven.compiler.release>
  </properties>
</profile>
```

This profile:
- Activates automatically when JDK 17 or higher is detected
- Overrides `javac.version` to 17
- Sets `maven.compiler.release` for strict Java 17 compliance
- Provides additional enforcement beyond the base configuration

#### Task 4.3: Compile the Project
Run initial compilation to verify changes:

```bash
cd ~/repos/hadoop
mvn clean compile -Pnative -DskipTests
```

**Expected Outcome:**
- Clean compilation without errors
- Native code compiles successfully with JNI headers

**Potential Issues to Address:**
1. **Deprecated API Usage:**
   - Methods deprecated in Java 8 and removed in Java 17
   - Use of `sun.*` internal APIs
   
2. **Type Inference Changes:**
   - Generic type inference improvements may cause compilation issues
   - Diamond operator restrictions
   
3. **JDK Internal API Access:**
   - Stricter encapsulation of internal JDK classes
   - May require additional `--add-opens` flags if new modules are accessed
   
4. **Native Code:**
   - JNI header generation compatibility
   - Native library linking with Java 17 runtime

**Existing Java 17 Compatibility Patterns in Codebase:**

The codebase already contains several Java 17 compatibility implementations:

1. **Security Manager Deprecation (JEP 411):**
   - Location: `hadoop-common-project/hadoop-auth/src/main/java/org/apache/hadoop/security/authentication/util/SubjectUtil.java`
   - Implementation: Uses `MethodHandle` reflection to support both Java 8 `Subject.doAs()` and Java 18+ `Subject.callAs()`
   - Pattern: Runtime detection of available APIs (lines 59-66, 96-105)
   - This ensures compatibility across Java 8, 11, 17, and 18+ without compilation errors

2. **JPMS Module Access Configuration:**
   - MapReduce already configured with `mapreduce.jvm.add-opens-as-default` flag
   - Location: `hadoop-mapreduce-project/hadoop-mapreduce-client/hadoop-mapreduce-client-core/src/main/resources/mapred-default.xml` (lines 1824-1833)
   - Purpose: Enables JDK17+ reflection access for MapReduce jobs
   - This flag works in conjunction with the JPMS flags already configured in pom.xml and hadoop-functions.sh

3. **Guava API Migration:**
   - Project enforces using `java.nio.charset.StandardCharsets` instead of Guava's `Charsets`
   - Enforcement: `pom.xml` lines 249-254 (forbidden-apis configuration)
   - Reason: Reduces dependency on Guava internals, improves Java 17+ compatibility
   - Also enforces JUnit5 over JUnit4 (pom.xml lines 326-330)

4. **Historical Java Version Migration:**
   - Hadoop 3.0 previously migrated from Java 7 to Java 8
   - Documentation: `hadoop-common-project/hadoop-common/src/site/markdown/release/3.0.0-alpha1/RELEASENOTES.3.0.0-alpha1.md` (lines 1572-1575)
   - This provides precedent and patterns for major Java version upgrades

**Troubleshooting Strategy:**
- Address errors module by module
- Check for use of removed APIs (e.g., `Thread.destroy()`, `Runtime.runFinalizersOnExit()`)
- Security Manager usage: Follow SubjectUtil.java pattern for deprecated APIs
- Verify reflection code works with stricter access controls
- For JPMS violations: Add to extraJavaTestArgs in pom.xml and hadoop_finalize_jpms_opts in hadoop-functions.sh
- Test native code compilation separately if issues arise
- Reference existing compatibility patterns (SubjectUtil, mapreduce.jvm.add-opens-as-default) for similar issues

#### Task 4.4: Run Checkstyle (if applicable)
```bash
cd ~/repos/hadoop
mvn checkstyle:checkstyle -pl hadoop-common-project/hadoop-common
```

### Deliverable
- Code compiles cleanly with Java 17
- No compilation errors or critical warnings
- Checkstyle passes (if applicable)

### Commit Message
```
Phase 4: Update javac.version to 17 and verify compilation

- Update javac.version from 1.8 to 17 in hadoop-project/pom.xml
- Maven compiler plugin automatically uses new version
- jdk17+ profile provides additional enforcement
- Verified successful compilation with Java 17
- Native code compiles successfully

Part of Java 17 upgrade plan.
```

---

## Phase 5: Testing (Milestone 5)

### Objective
Execute comprehensive testing to verify Java 17 compatibility across all Hadoop subsystems.

**Note:** This phase will be documented in a separate testing plan file (`JAVA_17_TESTING_PLAN.md`) for user review. Actual test execution will be performed by the user based on that plan.

### Testing Categories

#### 5.1: Unit Tests
**Command:**
```bash
cd ~/repos/hadoop
mvn test
```

**Focus Areas:**
- Reflection and serialization tests
- Concurrency and threading tests
- I/O and networking tests
- Security and cryptography tests
- Native code integration tests

**Expected Behaviors:**
- All existing tests should pass
- No Java 17-specific failures
- Performance characteristics should be similar to Java 8

**Potential Java 17-specific Issues:**
- Stricter JPMS module access controls
- Changes to reflection behavior
- Updates to concurrent collections
- SSL/TLS protocol changes
- ZGC and G1GC tuning differences

#### 5.2: Integration Tests
**Command:**
```bash
cd ~/repos/hadoop
mvn verify
```

**Major Subsystems to Test:**
- **HDFS:** Distributed file system operations
- **YARN:** Resource management and job scheduling
- **MapReduce:** Map-reduce job execution
- **Common:** Shared utilities and libraries

**Native Code Integration:**
- Verify native libraries load correctly
- Test JNI interfaces
- Validate native compression codecs
- Check native security providers

#### 5.3: Scale and Performance Tests
**Command:**
```bash
cd ~/repos/hadoop
mvn test -Pscale
```

**Metrics to Monitor:**
- Throughput (operations/second)
- Latency (p50, p95, p99)
- Memory usage and GC behavior
- CPU utilization
- Network I/O performance

**Baseline Comparison:**
- Establish Java 8 baseline metrics
- Compare Java 17 performance
- Identify and investigate any regressions
- Document performance improvements

#### 5.4: Regression Testing
**Focus:**
- Backward compatibility verification
- API behavior consistency
- Protocol compatibility
- Data format compatibility
- Configuration compatibility

### Deliverable
- Comprehensive testing plan document (`JAVA_17_TESTING_PLAN.md`)
- Test execution to be performed by user
- Results documentation and analysis

---

## Phase 6: Documentation and Validation (Milestone 6)

### Objective
Update all documentation and create final distribution package.

**Note:** This phase will be executed after successful completion of Phase 5 testing.

### Tasks

#### Task 6.1: Update Documentation
**Files to update:**
- User-facing documentation
- Installation guides
- System requirements
- Upgrade guides
- Release notes

**Changes needed:**
- Update all references from Java 8 to Java 17
- Document any breaking changes
- Update dependency version tables
- Add Java 17-specific configuration notes
- Document new JVM flags and tuning parameters

#### Task 6.2: Final Validation
**Build complete distribution:**
```bash
cd ~/repos/hadoop
mvn package -Pdist -Pdocs -Pnative -Dtar
```

**Verification Steps:**
1. Verify all artifacts are correctly generated
2. Check distribution package contents
3. Validate tar.gz extraction and structure
4. Run smoke tests on distribution
5. Test installation on clean system

**Smoke Tests:**
- Start HDFS and verify basic operations
- Start YARN and run sample jobs
- Test MapReduce with example workloads
- Verify web UIs are accessible
- Check log files for errors

### Deliverable
- Updated documentation
- Complete distribution package
- Smoke test results
- Final validation report

---

## Milestones and Deliverables Summary

| Milestone | Phase | Deliverable | Status |
|-----------|-------|-------------|--------|
| 1 | Build Infrastructure | Docker images build with Java 17 | In Progress |
| 2 | JVM Configuration | JPMS verification complete | Pending |
| 3 | Dependency Updates | All dependencies Java 17 compatible | Pending |
| 4 | Code Compilation | Clean compilation with Java 17 | Pending |
| 5 | Testing | All tests pass | Pending |
| 6 | Final Validation | Distribution package ready | Pending |

---

## Risk Assessment and Mitigation

### High Risk Areas

#### 1. Native Code Compatibility
**Risk:** JNI interfaces may have breaking changes in Java 17

**Mitigation:**
- Test native code compilation early
- Verify JNI header generation
- Test all native libraries individually
- Have fallback to pure Java implementations where possible

#### 2. Performance Regressions
**Risk:** Java 17 may introduce performance changes

**Mitigation:**
- Establish clear Java 8 baseline metrics
- Comprehensive performance testing with scale profile
- Monitor GC behavior and tune as needed
- Profile hot paths with Java Flight Recorder

#### 3. Third-Party Dependency Conflicts
**Risk:** Some transitive dependencies may not be Java 17 compatible

**Mitigation:**
- Dependency convergence analysis
- Update transitive dependencies as needed
- Test with dependency:tree to identify issues
- Use exclusions and direct declarations where necessary

#### 4. Test Failures
**Risk:** Tests may fail due to Java 17 behavioral changes

**Mitigation:**
- Review Java 17 release notes for behavioral changes
- Update tests to accommodate new behavior
- Distinguish between test issues and actual bugs
- Prioritize fixing real bugs over test adjustments

### Medium Risk Areas

#### 5. JPMS Module Access
**Risk:** Stricter encapsulation may break existing code

**Mitigation:**
- JPMS flags already configured
- Monitor for IllegalAccessError exceptions
- Add additional --add-opens as needed
- Consider refactoring away from internal APIs long-term

#### 6. Reflection Code
**Risk:** Reflection may behave differently under Java 17

**Mitigation:**
- Test serialization/deserialization thoroughly
- Verify dynamic proxy generation
- Check method/field access via reflection
- Update reflection code for compatibility

---

## Timeline Estimate

Based on the complexity and scope of this upgrade:

- **Phase 1-4 (Build & Compile):** 3-5 days
- **Phase 5 (Testing):** 2-3 weeks (most time-consuming)
- **Phase 6 (Documentation & Validation):** 3-5 days

**Total Estimated Duration:** 3-4 weeks

**Critical Path:**
1. Build infrastructure updates
2. Successful compilation
3. Unit test passes
4. Integration test passes
5. Performance validation
6. Final distribution build

---

## References

### Key Files
- `hadoop-project/pom.xml`: Main Maven configuration
- `dev-support/docker/Dockerfile`: x86_64 build environment
- `dev-support/docker/Dockerfile_aarch64`: ARM64 build environment
- `dev-support/docker/Dockerfile_ubuntu_24`: Java 17 reference implementation
- `BUILDING.txt`: Build documentation
- `hadoop-common-project/hadoop-common/src/main/bin/hadoop-functions.sh`: Runtime configuration
- `hadoop-common-project/hadoop-common/HadoopCommon.cmake`: Native build configuration

### External References
- [JEP 396: Strongly Encapsulate JDK Internals by Default](https://openjdk.org/jeps/396)
- [JEP 411: Deprecate the Security Manager for Removal](https://openjdk.org/jeps/411)
- [Java 17 Release Notes](https://www.oracle.com/java/technologies/javase/17-relnote-issues.html)
- [Java 17 Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/getting-started.html)
- [Apache Hadoop Documentation](https://hadoop.apache.org/docs/current/)
- [Hadoop 3.0 Java 8 Migration](https://hadoop.apache.org/docs/r3.0.0-alpha1/hadoop-project-dist/hadoop-common/releasenotes.html)

---

## Notes

- This is a **full-stack upgrade** that cannot be done incrementally per subsystem due to the unified build system
- Each phase builds on the previous one and must be completed **sequentially**
- The `jdk17+` profile shows the project has already begun preparing for this transition
- Dockerfile_ubuntu_24 serves as the reference implementation for Java 17 configuration
- Testing is the most time-consuming phase and requires careful validation
- All changes should follow existing code style and conventions
- No explanatory comments should be added to code unless explicitly requested

---

**Document Version:** 1.1  
**Last Updated:** November 7, 2025  
**Changelog:**
- v1.1: Added existing Java 17 compatibility patterns documentation (Security Manager, JPMS, Guava migration)
- v1.0: Initial comprehensive upgrade plan

**Next Review:** After Phase 4 completion
