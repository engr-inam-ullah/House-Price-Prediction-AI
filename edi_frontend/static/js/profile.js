$("#profileForm").onsubmit = async (e) => {
  e.preventDefault();
  try {
    await api("/api/profile", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(Object.fromEntries(new FormData(e.target))) });
    location.reload();
  } catch (err) { toast(err.message); }
};
$("#photo").onchange = (e) => {
  const file = e.target.files[0];
  if (!file) return;
  if (file.size > 1.5e6) return toast("Please choose an image under 1.5 MB");
  const reader = new FileReader();
  reader.onload = () => {
    try { localStorage.setItem("edi-photo", reader.result); showPhoto(reader.result); } catch (err) { toast("Could not save photo"); }
  };
  reader.readAsDataURL(file);
};
