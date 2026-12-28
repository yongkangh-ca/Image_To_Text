// Connects the parts of the page: getting a picture (paste, drop or file),
// the Recognize button, and copying the text.

import { recognizePicture } from "./python_calls.js";

const BYTES_PER_MEGABYTE = 1024 * 1024;
const MAX_PICTURE_MEGABYTES = 40;

const findElement = (id) => document.getElementById(id);
const pictureArea = findElement("picture-area");
const pictureFrame = findElement("picture-frame");
const pictureImage = findElement("picture");
const pictureFileInput = findElement("picture-file");
const recognizeButton = findElement("recognize-button");
const copyButton = findElement("copy-button");
const recognizedText = findElement("recognized-text");

let currentPicture = null; // the picture file that is on the page now

function showMessage(text, isError = false) {
  const message = findElement("message");
  message.textContent = text;
  message.classList.toggle("is-error", isError);
}

function setText(text) {
  recognizedText.value = text;
  copyButton.disabled = !text;
}

// ---------- Getting a picture ----------

function showPicture(file) {
  if (!file.type.startsWith("image/")) {
    showMessage("This file is not a picture. Please use a JPG, PNG, WebP or BMP file.", true);
    return;
  }
  if (file.size > MAX_PICTURE_MEGABYTES * BYTES_PER_MEGABYTE) {
    showMessage(`This file is too big. The limit is ${MAX_PICTURE_MEGABYTES} MB.`, true);
    return;
  }
  if (pictureImage.src) URL.revokeObjectURL(pictureImage.src);
  currentPicture = file;
  pictureImage.src = URL.createObjectURL(file);
  pictureFrame.hidden = false;
  pictureFrame.classList.remove("is-reading");
  findElement("paste-hint").hidden = true;
  findElement("desk-surface").scrollTop = 0;
  // The old text belongs to the old picture
  setText("");
  recognizeButton.disabled = false;
  showMessage("The picture is ready. Click Recognize text.");
}

function handlePaste(event) {
  const clipboard = event.clipboardData;
  const hasText = clipboard.types.includes("text/plain");
  // Let the user paste words into the text field. Word and Excel copy words
  // together with a picture of them; in the text field, the words are wanted.
  if (event.target === recognizedText && hasText) return;
  event.preventDefault();
  const pastedFile = clipboard.files[0];
  if (pastedFile) {
    showPicture(pastedFile);
  } else {
    showMessage("There is no picture on the clipboard. Copy a picture or take a screenshot (Win+Shift+S) first.", true);
  }
}

function handleDrop(event) {
  // Without this, the window would leave the app and show only the file
  event.preventDefault();
  pictureArea.classList.remove("is-drop-target");
  const droppedFile = event.dataTransfer.files[0];
  if (droppedFile) showPicture(droppedFile);
}

// ---------- Recognizing ----------

async function recognizeCurrentPicture() {
  const picture = currentPicture;
  recognizeButton.disabled = true;
  pictureFrame.classList.add("is-reading");
  showMessage("Reading the text...");
  try {
    const text = await recognizePicture(picture);
    // The user may have pasted another picture while this one was read
    if (picture === currentPicture) showResult(text);
  } catch (problem) {
    if (picture === currentPicture) showMessage(problem.message, true);
  } finally {
    // For a newer picture, showPicture() has already done this
    if (picture === currentPicture) {
      recognizeButton.disabled = false;
      pictureFrame.classList.remove("is-reading");
    }
  }
}

function showResult(text) {
  setText(text);
  if (!text) {
    showMessage("No text was found. Try a sharper picture, or one with bigger text.", true);
    return;
  }
  const lineCount = text.split("\n").length;
  showMessage(`Found ${lineCount} ${lineCount === 1 ? "line" : "lines"} of text.`);
}

// ---------- Copying ----------

async function copyText() {
  try {
    await navigator.clipboard.writeText(recognizedText.value);
    showMessage("Copied. Paste it anywhere with Ctrl+V.");
  } catch {
    recognizedText.select();
    showMessage("Windows did not allow copying. The text is selected: press Ctrl+C.", true);
  }
}

// ---------- Buttons, paste and drop ----------

recognizeButton.addEventListener("click", recognizeCurrentPicture);
copyButton.addEventListener("click", copyText);
recognizedText.addEventListener("input", () => { copyButton.disabled = !recognizedText.value; });
pictureFileInput.addEventListener("change", () => {
  const chosenFile = pictureFileInput.files[0];
  if (chosenFile) showPicture(chosenFile);
  // Without this, choosing the same file again would do nothing
  pictureFileInput.value = "";
});
document.addEventListener("paste", handlePaste);
document.addEventListener("dragover", (event) => {
  event.preventDefault();
  pictureArea.classList.add("is-drop-target");
});
document.addEventListener("dragleave", () => pictureArea.classList.remove("is-drop-target"));
document.addEventListener("drop", handleDrop);
