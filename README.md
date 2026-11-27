# Flutter OHOS Android engine Maven repository

Static Maven artifacts for Operit2's Android arm64 release engine.

Version `1.0.0-42d3d75a-operit.13` contains the Android Platform View embedding changes from Flutter fork commit `dbcdcbbb37c78fb9861419ddbada2219c270b0e3`. It packages the previously published Operit 9.2 native engine unchanged, and replaces six compiled embedding class files with code compiled from that commit. `provenance.json` records hashes and the exact replaced entries. The remaining embedding files retain the upstream 42d3d75a/Operit 9.2 versions.

The Android embedding tests were run against the release embedding dependencies on Android API 34 through Robolectric. Device testing established lower native view traversal cost, but did not establish improved overall scrolling performance. These artifacts preserve the existing native Hybrid Composition behavior.

Repository: `https://aaswordman.github.io/flutter-ohos-engine-maven/`. The engine is distributed under the included BSD license.
