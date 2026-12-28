// The call to Python (image_to_text/page_bridge.py). Problems become an Error
// with a message that can be shown to the user.

// pywebview adds window.pywebview.api a moment after the page has loaded
function waitForPython() {
  if (window.pywebview?.api?.recognize_picture) return Promise.resolve();
  return new Promise((resolve) => {
    window.addEventListener("pywebviewready", resolve, { once: true });
  });
}

function readAsBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    // The result looks like "data:image/png;base64,AAAA". Python needs the part after the comma.
    reader.onload = () => resolve(reader.result.split(",")[1]);
    reader.onerror = () => reject(new Error("The picture could not be read. Please paste it again."));
    reader.readAsDataURL(file);
  });
}

export async function recognizePicture(pictureFile) {
  const base64Picture = await readAsBase64(pictureFile);
  await waitForPython();
  let answer;
  try {
    answer = await window.pywebview.api.recognize_picture(base64Picture);
  } catch (problem) {
    console.error(problem);
    throw new Error("Something went wrong while reading. Try again, or restart the app.");
  }
  if (answer.error) throw new Error(answer.error);
  return answer.text;
}
