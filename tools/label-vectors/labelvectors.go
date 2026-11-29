// Label Vectors: drag Flexi .fs files (or a folder of them) onto LabelVectors.exe.
// Each design is saved without its embedded pictures (scans, photos), so only the drawing is left,
// as an .svg and a vectors-only .fs, in a folder "<folder> - vectors" next to the originals,
// and the whole lot is packed into "<folder> - vectors.zip" ready to send.
// The originals are never changed.
//
// Built from Sign Design and Cut's converter (SignConvert): build.sh copies its source, renames its
// main() and adds this file. See README.md.
package main

import (
	"archive/zip"
	"bufio"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"strings"
)

// stripPictures is read by writeOutputs (patched in by build.sh).
var stripPictures = true

var reImage = regexp.MustCompile(`(?s)<image\b[^>]*?(/>|>.*?</image>)`)
var rePattern = regexp.MustCompile(`(?s)<pattern\b[^>]*>\s*<image\b.*?</pattern>`)

func noPictures(svg string) string {
	svg = rePattern.ReplaceAllString(svg, "")
	return reImage.ReplaceAllString(svg, "")
}

func main() {
	fmt.Println("Label Vectors - saves Flexi designs without their pictures, so they are small enough to send.")
	fmt.Println()
	args := os.Args[1:]
	if len(args) == 0 {
		fmt.Println("Drag .fs files, or a folder of them, onto LabelVectors.exe.")
		pause()
		return
	}
	files := collect(args)
	if len(files) == 0 {
		fmt.Println("No .fs files found.")
		pause()
		return
	}
	first := args[0]
	if st, err := os.Stat(first); err == nil && !st.IsDir() {
		first = filepath.Dir(first)
	}
	first = strings.TrimRight(first, `\/`)
	outDir = first + " - vectors"
	fmt.Printf("%d designs. Saving to %s\n\n", len(files), outDir)
	var before, after int64
	nOK, nFail := 0, 0
	for i, f := range files {
		fmt.Printf("[%d/%d] %s ... ", i+1, len(files), filepath.Base(f))
		if st, err := os.Stat(f); err == nil {
			before += st.Size()
		}
		r := convert(f, "svg,fs")
		if r.status == "FAIL" {
			nFail++
			fmt.Printf("FAILED: %s\n", r.msg)
			continue
		}
		nOK++
		var size int64
		for _, o := range strings.Split(r.out, ", ") {
			if st, err := os.Stat(o); err == nil {
				size += st.Size()
			}
		}
		after += size
		fmt.Printf("OK (%s)\n", human(size))
	}
	zipPath := outDir + ".zip"
	if err := zipFolder(outDir, zipPath); err != nil {
		fmt.Println("\nCould not make the zip:", err)
	} else if st, err := os.Stat(zipPath); err == nil {
		fmt.Printf("\nDone: %d saved, %d failed. Originals %s, zip %s:\n%s\n", nOK, nFail, human(before), human(st.Size()), zipPath)
	}
	pause()
}

func human(n int64) string {
	switch {
	case n >= 1<<20:
		return fmt.Sprintf("%.1f MB", float64(n)/(1<<20))
	case n >= 1<<10:
		return fmt.Sprintf("%d KB", n>>10)
	}
	return fmt.Sprintf("%d bytes", n)
}

func pause() {
	fmt.Println("\nPress Enter to close.")
	bufio.NewReader(os.Stdin).ReadString('\n')
}

func zipFolder(dir, zipPath string) error {
	zf, err := os.Create(zipPath)
	if err != nil {
		return err
	}
	defer zf.Close()
	zw := zip.NewWriter(zf)
	defer zw.Close()
	return filepath.Walk(dir, func(p string, info os.FileInfo, err error) error {
		if err != nil || info.IsDir() {
			return err
		}
		rel, _ := filepath.Rel(dir, p)
		w, err := zw.Create(filepath.ToSlash(rel))
		if err != nil {
			return err
		}
		f, err := os.Open(p)
		if err != nil {
			return err
		}
		defer f.Close()
		_, err = io.Copy(w, f)
		return err
	})
}
