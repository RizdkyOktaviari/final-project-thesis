# Dataset Sequence Diagram Mermaid untuk Consistency Checking

Sumber requirements: https://github.com/RizdkyOktaviari/final-project-thesis/tree/main/data/requirements%20text

Dataset terdiri dari **150 sequence diagram** dalam format Mermaid (.mmd). Setiap file dipetakan ke **satu** header `REQ` atau `KON` di 10 modul. Pemeriksaan detail terhadap implementasi dan requirement masih berlangsung; pemetaan satu banding satu tidak berarti isi setiap diagram telah lengkap atau terverifikasi. Tidak ada injeksi inkonsistensi semantik yang disengaja.

## Struktur
- `diagrams/*.mmd`: satu sequence diagram per berkas.
- `manifest.json`: pemetaan diagram dan requirement terkait.
- `ground_truth.csv`: label dan penjelasan injeksi kesalahan.

## Catatan penggunaan penelitian
- Angka label 0 berarti tidak ada kesalahan *yang sengaja diinjeksi*, **bukan** jaminan diagram sempurna.
- Tidak ada diagram yang saat ini berlabel 1; label injeksi sebelumnya telah dicabut ketika diagram diselaraskan dengan implementasi aktif.
- Pemisahan evaluasi: berikan model hanya requirements dan berkas diagram, **jangan** berikan manifest atau ground truth saat inferensi.
- Tetapkan terlebih dahulu unit penilaian (diagram atau pasangan requirement–diagram), kemudian lakukan review dan anotasi pakar untuk membangun gold standard.
- Untuk hasil yang reprodusibel, kunci revisi commit dan validasi sintaks Mermaid sebelum eksperimen.
- Beberapa sumber requirements memiliki ambiguitas yang harus diselesaikan sebelum pengujian konsistensi berbasis aturan spesifik.
