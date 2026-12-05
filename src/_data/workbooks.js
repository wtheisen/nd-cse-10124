/**
 * One page per unit workbook (workbook_NN.html), for every "Practice Packet NN" on the schedule.
 * Links come from the Resources sheet's Assignments rows "Workbook NN" (a PDF in Drive, or a
 * Google Slides deck) and "Workbook NN (Black & White)" (the copy for black-and-white printers).
 */
module.exports = async function() {
  const [schedule, resources] = await Promise.all([
    require('./schedule.js')(),
    require('./resources.js')()
  ]);

  // every resource row by its name, the Assignments tab's first
  const byName = new Map();
  const lists = [resources['lec-assignments'] || [], ...Object.values(resources)];
  for (const list of lists) {
    for (const r of list) {
      const key = (r.name || '').trim().toLowerCase();
      if (key && r.link && !byName.has(key)) byName.set(key, r);
    }
  }
  const linkOf = name => byName.get(name.toLowerCase())?.link || '';

  const pages = new Map();
  for (const unit of schedule) {
    for (const day of unit.days || []) {
      for (const name of day.assignments || []) {
        const match = name.match(/^Practice Packet\s+(\d+)$/i);
        if (!match) continue;
        const number = match[1].padStart(2, '0');
        const slug = `workbook_${number}`;
        if (pages.has(slug)) continue;
        const title = `Workbook ${number}`;
        const link = linkOf(title);
        const driveFile = link.match(/^https:\/\/drive\.google\.com\/file\/d\/([A-Za-z0-9_-]+)/);
        const slides = link.match(/^https:\/\/docs\.google\.com\/presentation\/d\/([A-Za-z0-9_-]+)/);
        pages.set(slug, {
          title, slug, number,
          date: day.date,
          link,
          copyLink: slides ? `https://docs.google.com/presentation/d/${slides[1]}/copy` : '',
          pdfLink: slides ? `https://docs.google.com/presentation/d/${slides[1]}/export/pdf` : '',
          previewLink: driveFile ? `https://drive.google.com/file/d/${driveFile[1]}/preview`
            : slides ? `https://docs.google.com/presentation/d/${slides[1]}/embed?start=false&loop=false` : '',
          isSlides: !!slides,
          monoLink: linkOf(`${title} (Black & White)`),
          practiceLink: linkOf(`Practice Packet ${number}`)
        });
      }
    }
  }

  const workbooks = [...pages.values()];
  console.log(`[11ty] Found ${workbooks.length} workbooks: ${workbooks.map(w => w.number).join(', ')}`);
  return workbooks;
};
