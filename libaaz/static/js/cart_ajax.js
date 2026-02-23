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

var TOAST_DURATION_MS = 3500;

function showToast(type, message) {
  var container = document.getElementById("toast-container");
  if (!container) return;

  // type: "success" | "error" | "info"
  var variantClass = type === "error" ? "toast-error" : type === "info" ? "toast-info" : "";

  var toast = document.createElement("div");
  toast.className = "toast" + (variantClass ? " " + variantClass : "");
  toast.innerHTML =
    '<div class="toast-check">' +
      '<svg viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg>' +
    '</div>' +
    '<span class="toast-text">' + (message || "") + '</span>';

  container.appendChild(toast);

  // Trigger show animation on next frame
  requestAnimationFrame(function () {
    requestAnimationFrame(function () {
      toast.classList.add("toast-show");
    });
  });

  // Auto-dismiss
  setTimeout(function () {
    toast.classList.remove("toast-show");
    toast.classList.add("toast-hide");
    setTimeout(function () { toast.remove(); }, 300);
  }, TOAST_DURATION_MS);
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
    var productName = data.product_name || "Item";
    showToast("success", productName + " added to the cart successfully.");
  } catch (err) {
    showToast("error", "Network error. Please try again.");
  }
});
