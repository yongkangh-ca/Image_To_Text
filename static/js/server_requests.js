// The request to the server (app.py). Problems become an Error with a
// message that can be shown to the user.

export async function recognizePicture(pictureFile) {
  const form = new FormData();
  form.append("picture", pictureFile);

  let response;
  try {
    response = await fetch("/api/recognize", { method: "POST", body: form });
  } catch {
    throw new Error("The program does not answer. Start Image To Text again, then reload this page.");
  }
  const answer = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(answer.error || "Something went wrong. Please try again.");
  }
  return answer.text;
}
