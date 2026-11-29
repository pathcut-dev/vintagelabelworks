# Label Vectors

Makes Flexi `.fs` designs small enough to send by dropping their embedded pictures (scans and photos used as
templates). Only the drawing is kept.

**Use:** drag `.fs` files, or a whole folder, onto `LabelVectors.exe`. Next to the folder it makes
`<folder> - vectors` (each design as `.svg` and as a vectors-only `.fs`) and `<folder> - vectors part 1.zip`,
`part 2.zip`... holding the `.svg` copies, each under 9 MB so they can be uploaded and fetched one at a time. The originals are never changed. Windows may ask "Windows protected your PC" the first time:
More info > Run anyway.

**Build:** `tools/label-vectors/build.sh <Design repo checkout>` (needs Go). It copies Sign Design and Cut's converter
(`Small tools/SignConvert source/source` in signdesignandcut-source/Design), steps its own `main()` aside, has its
`writeOutputs` drop `<image>` elements, and adds `labelvectors.go`. The built programs are not kept in the repository.
