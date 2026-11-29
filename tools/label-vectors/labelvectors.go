// Label Vectors: drag Flexi .fs files (or a folder of them) onto LabelVectors.exe.
// Each design is saved without its embedded pictures (scans, photos), so only the drawing is left,
// as an .svg and a vectors-only .fs, in a folder "<folder> - vectors" next to the originals,
// and the .svg copies are packed into "<folder> - vectors part N.zip" files of at most 9 MB each,
// small enough to upload and fetch one at a time.
// The originals are never changed.
//
// Built from Sign Design and Cut's converter (SignConvert): build.sh copies its source, renames its
// main() and adds this file. See README.md.
package main

import (
	"archive/zip"
	"bufio"
	"bytes"
	"fmt"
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
	parts, big, err := zipParts(outDir, outDir+" part", 9<<20)
	if err != nil {
		fmt.Println("\nCould not make the zips:", err)
	}
	fmt.Printf("\nDone: %d saved, %d failed. Originals %s, vectors %s.\n", nOK, nFail, human(before), human(after))
	if len(parts) > 0 {
		fmt.Printf("To send: %d zip file(s), each under 9 MB, next to the folder:\n", len(parts))
		for _, p := range parts {
			fmt.Println("  " + filepath.Base(p))
		}
	}
	for _, b := range big {
		fmt.Println("  (on its own, over 9 MB even without pictures: " + b + ")")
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

// zipParts packs the .svg files of dir into "<stem> N.zip" files of at most limit bytes each.
// A drawing that is bigger than limit on its own still gets a zip of its own (listed in big).
func zipParts(dir, stem string, limit int64) (parts, big []string, err error) {
	old, _ := filepath.Glob(stem + " *.zip")
	for _, o := range old {
		os.Remove(o)
	}
	type packed struct {
		name string
		data []byte
	}
	var items []packed
	entries, err := os.ReadDir(dir)
	if err != nil {
		return nil, nil, err
	}
	for _, e := range entries {
		if e.IsDir() || !strings.EqualFold(filepath.Ext(e.Name()), ".svg") {
			continue
		}
		raw, err := os.ReadFile(filepath.Join(dir, e.Name()))
		if err != nil {
			return parts, big, err
		}
		var buf bytes.Buffer
		zw := zip.NewWriter(&buf)
		w, _ := zw.Create(e.Name())
		w.Write(raw)
		zw.Close()
		items = append(items, packed{e.Name(), raw})
		if int64(buf.Len()) > limit {
			big = append(big, e.Name())
		}
		_ = buf
	}
	var cur *zip.Writer
	var curFile *os.File
	var curSize int64
	closeCur := func() {
		if cur != nil {
			cur.Close()
			curFile.Close()
			cur = nil
		}
	}
	for _, it := range items {
		var one bytes.Buffer
		zw := zip.NewWriter(&one)
		w, _ := zw.Create(it.name)
		w.Write(it.data)
		zw.Close()
		size := int64(one.Len())
		if cur != nil && curSize+size > limit {
			closeCur()
		}
		if cur == nil {
			name := fmt.Sprintf("%s %d.zip", stem, len(parts)+1)
			if curFile, err = os.Create(name); err != nil {
				return parts, big, err
			}
			cur = zip.NewWriter(curFile)
			curSize = 0
			parts = append(parts, name)
		}
		w, err := cur.Create(it.name)
		if err != nil {
			return parts, big, err
		}
		w.Write(it.data)
		curSize += size
	}
	closeCur()
	return parts, big, nil
}
