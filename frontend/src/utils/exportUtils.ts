import jsPDF from 'jspdf';

export function exportCSV(data: Record<string, any>[], filename: string) {
  if (!data.length) return;
  const headers = Object.keys(data[0]);
  const csv = [
    headers.join(','),
    ...data.map((row) => headers.map((h) => `"${String(row[h] ?? '').replace(/"/g, '""')}"`).join(',')),
  ].join('\n');
  const blob = new Blob([csv], { type: 'text/csv' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = `${filename}.csv`; a.click();
  URL.revokeObjectURL(url);
}

export function exportPDF(data: Record<string, any>[], filename: string, title: string) {
  const doc = new jsPDF();
  doc.setFontSize(16);
  doc.text(title, 14, 20);
  doc.setFontSize(8);
  doc.text(`Generated: ${new Date().toLocaleString()}`, 14, 28);

  if (data.length) {
    const headers = Object.keys(data[0]);
    let y = 36;
    doc.setFontSize(7);
    headers.forEach((h, i) => doc.text(h, 14 + i * 30, y));
    y += 6;
    data.slice(0, 50).forEach((row) => {
      if (y > 280) { doc.addPage(); y = 20; }
      headers.forEach((h, i) => doc.text(String(row[h] ?? '').slice(0, 18), 14 + i * 30, y));
      y += 5;
    });
  }
  doc.save(`${filename}.pdf`);
}
