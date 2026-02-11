function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(";").shift();
  return "";
}

function updateCartCount(count) {
  const el = document.querySelector("[data-cart-count]");
  if (el) el.textContent = String(count ?? 0);
}

function showToast(type, message) {
  const container = document.getElementById("toast-container");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
    <div class="toast-body">
      <div class="toast-title">${type === "success" ? "Success" : type === "error" ? "Error" : "Info"}</div>
      <div class="toast-msg">${message || ""}</div>
    </div>
  `;

  container.appendChild(toast);
  requestAnimationFrame(() => toast.classList.add("toast-show"));

  setTimeout(() => {
    toast.classList.remove("toast-show");
    setTimeout(() => toast.remove(), 250);
  }, 3500);
}

document.addEventListener("click", async (e) => {
  const a = e.target.closest("a[data-ajax-cart=\"1\"]");
  if (!a) return;

  e.preventDefault();
  const url = a.getAttribute("href");
  if (!url) return;

  try {
    const res = await fetch(url, {
      method: "POST",
      headers: {
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRFToken": getCookie("csrftoken"),
      },
    });
    const data = await res.json();

    if (!res.ok || !data.ok) {
      showToast("error", data.message || "Could not add to cart.");
      if (typeof data.cart_count !== "undefined") updateCartCount(data.cart_count);
      return;
    }

    updateCartCount(data.cart_count);
    showToast("success", data.message || "Added to cart.");
  } catch (err) {
    showToast("error", "Network error. Please try again.");
  }
});
