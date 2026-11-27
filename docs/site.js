const image = document.querySelector('#scene');
const viewLabel = document.querySelector('#viewlabel');
const buttons = document.querySelectorAll('[data-view]');
for (const button of buttons) {
  button.addEventListener('click', () => {
    for (const option of buttons) option.setAttribute('aria-pressed', String(option === button));
    image.src = 'media/' + button.dataset.view + '.png';
    image.alt = '冻结灰模布局 · ' + button.textContent;
    viewLabel.textContent = '固定视角 / ' + button.textContent;
  });
}
document.querySelector('#copy').addEventListener('click', async () => {
  const snippet = document.querySelector('#snippet');
  const status = document.querySelector('#copied');
  try {
    await navigator.clipboard.writeText(snippet.textContent);
    status.textContent = '示例已复制';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(snippet);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    status.textContent = '示例已选中，请使用系统复制命令';
  }
});
