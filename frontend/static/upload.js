// Головна: обрати файл (або перетягнути) -> POST /api/upload -> показати посилання.
const form = document.getElementById('uploadForm');
const input = document.getElementById('fileInput');
const drop = document.getElementById('dropArea');
const label = drop.querySelector('.drop-main');
const errorBox = document.getElementById('uploadError');
const resultBox = document.getElementById('uploadResult');

// Випадкова картинка під формою (1.png ... 5.png з шаблону)
const hero = Math.floor(Math.random() * 5) + 1;
document.getElementById('heroImage').style.backgroundImage = `url('/static/img/${hero}.png')`;

// Drag & drop: показуємо ім'я обраного файлу
const showName = () => { if (input.files.length) label.textContent = input.files[0].name; };
input.addEventListener('change', showName);
['dragenter', 'dragover'].forEach(e => drop.addEventListener(e, ev => { ev.preventDefault(); drop.classList.add('dragover'); }));
['dragleave', 'drop'].forEach(e => drop.addEventListener(e, ev => { ev.preventDefault(); drop.classList.remove('dragover'); }));
drop.addEventListener('drop', ev => { input.files = ev.dataTransfer.files; showName(); });

form.addEventListener('submit', async (event) => {
  event.preventDefault();  // не переходимо на /api/upload, лишаємось на сторінці
  errorBox.hidden = true;
  resultBox.hidden = true;

  const response = await fetch('/api/upload', { method: 'POST', body: new FormData(form) });
  // Файл > 6 МБ Nginx відріже сам (413) і поверне HTML, а не JSON — тому .catch
  const data = await response.json().catch(() => ({
    error: response.status === 413 ? 'Файл завеликий, максимум 5 МБ' : `Помилка ${response.status}`,
  }));

  if (!response.ok) {
    errorBox.textContent = data.error;
    errorBox.hidden = false;
    return;
  }
  document.getElementById('resultName').textContent = data.original_name;
  document.getElementById('resultLink').value = new URL(data.url, location.href).href;
  document.getElementById('resultPreview').src = data.url;  // картинку віддає Nginx
  resultBox.hidden = false;
  form.reset();
  label.textContent = 'Оберіть файл або перетягніть сюди';
});

document.getElementById('copyBtn').addEventListener('click', (event) => {
  navigator.clipboard.writeText(document.getElementById('resultLink').value);
  event.target.textContent = 'Скопійовано';
});
