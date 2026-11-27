# Flutter OHOS Android engine Maven repository

Static Maven artifacts for Operit2 Android builds, hosted on the project owner's GitHub Pages.

`1.0.0-42d3d75a-operit.13` publishes debug, profile, and release Java embeddings and the Android arm64 release native engine. The embeddings contain the three Platform View classes from Flutter fork commit `dbcdcbbb37c78fb9861419ddbada2219c270b0e3`. The arm64 native library is unchanged from the previously published `operit.9.2` engine. All other files in each embedding are unchanged from the matching 42d3d75a artifact. `provenance.json` records hashes and replaced class entries.

The Android embedding regression suites passed for API 28 and 34, including API 34 tests compiled against the release embedding. Device measurements showed lower native view traversal cost; overall scrolling jank did not improve in that experiment. Native Hybrid Composition remains in use.

Repository: https://aaswordman.github.io/flutter-ohos-engine-maven/

The engine is distributed under the included BSD license.
