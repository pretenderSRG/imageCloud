// Сторінка /images-list?page=N: бере JSON з GET /api/images?page=N і малює таблицю.
const page = Number(new URLSearchParams(location.search).get('page')) || 1;

// Ім'я файлу придумав користувач — перед вставкою в HTML екрануємо (захист від XSS)
const esc = (text) => String(text).replace(/[&<>"']/g, ch => `&#${ch.charCodeAt(0)};`);

function rowHtml(img) {
  return `<tr>
    <td class="file"><a href="${esc(img.url)}" target="_blank">
      <img class="thumb" src="${esc(img.url)}" alt="">${esc(img.filename)}</a></td>
    <td>${esc(img.original_name)}</td>
    <td>${img.size_kb} КБ</td>
    <td>${esc(img.upload_time)}</td>
    <td>${esc(img.file_type)}</td>
    <td><button class="btn btn-danger" data-id="${img.id}">Видалити</button></td>
  </tr>`;
}

function setPageLink(link, number, enabled) {
  link.classList.toggle('btn-disabled', !enabled);
  if (enabled) link.href = `/images-list?page=${number}`;
  else link.removeAttribute('href');
}

async function load() {
  const response = await fetch(`/api/images?page=${page}`);
  const data = await response.json();

  document.getElementById('total').textContent = `· ${data.total}`;
  document.getElementById('rows').innerHTML = data.items.length
    ? data.items.map(rowHtml).join('')
    : '<tr><td colspan="6" class="empty">Зображень поки немає.</td></tr>';
  document.getElementById('pageNum').textContent = `Сторінка ${data.page} з ${data.pages}`;
  setPageLink(document.getElementById('prev'), data.page - 1, data.page > 1);
  setPageLink(document.getElementById('next'), data.page + 1, data.page < data.pages);
}

// Видалення: DELETE /api/images/<id>, потім перемалювати сторінку
document.getElementById('rows').addEventListener('click', async (event) => {
  const id = event.target.dataset.id;
  if (!id) return;
  const response = await fetch(`/api/images/${id}`, { method: 'DELETE' });
  if (!response.ok) {
    alert((await response.json()).error);
  }
  load();
});

load();
