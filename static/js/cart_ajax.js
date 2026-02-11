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

var TOAST_DURATION_MS = 5000;
var TOAST_MESSAGES = {
  cart: { title: "Success", message: "Added to cart." },
  wishlist: { title: "Success", message: "Added to wishlist." },
  wishlist_remove: { title: "Done", message: "Removed from wishlist." },
  compare: { title: "Success", message: "Added to compare." },
  compare_remove: { title: "Done", message: "Removed from compare." }
};

function showToast(typeOrKind, messageOrBlank) {
  var container = document.getElementById("toast-container");
  if (!container) return;

  var type = "success";
  var title = "Success";
  var message = "";

  if (TOAST_MESSAGES[typeOrKind]) {
    var preset = TOAST_MESSAGES[typeOrKind];
    title = preset.title;
    message = preset.message;
  } else {
    type = typeOrKind === "error" ? "error" : typeOrKind === "info" ? "info" : "success";
    title = type === "success" ? "Success" : type === "error" ? "Error" : "Info";
    message = messageOrBlank || "";
  }

  var toast = document.createElement("div");
  toast.className = "toast toast-" + type;
  toast.innerHTML =
    '<button type="button" class="toast-close" aria-label="Close">&times;</button>' +
    '<div class="toast-content">' +
      '<div class="toast-icon"><i class="fas fa-check"></i></div>' +
      '<div class="toast-body">' +
        '<div class="toast-title">' + title + '</div>' +
        '<div class="toast-msg">' + message + '</div>' +
        '<div class="toast-hint"><span class="toast-stop">Click to stop</span></div>' +
      '</div>' +
    '</div>' +
    '<div class="toast-progress-track"><div class="toast-progress-fill" data-fill></div></div>';

  var fill = toast.querySelector("[data-fill]");
  var stopped = false;
  var startTime = Date.now();
  var anim = null;

  function close() {
    toast.classList.remove("toast-show");
    setTimeout(function () { toast.remove(); }, 250);
    if (anim) clearInterval(anim);
  }

  function tick() {
    if (stopped) return;
    var elapsed = Date.now() - startTime;
    var remaining = Math.max(0, 1 - elapsed / TOAST_DURATION_MS);
    fill.style.width = (remaining * 100) + "%";
    if (remaining <= 0) close();
  }

  toast.querySelector(".toast-close").addEventListener("click", close);
  toast.querySelector(".toast-stop").addEventListener("click", function () { stopped = true; });

  container.appendChild(toast);
  requestAnimationFrame(function () { toast.classList.add("toast-show"); });

  anim = setInterval(tick, 50);
  setTimeout(function () { if (!stopped) close(); }, TOAST_DURATION_MS);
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
    showToast("cart");
  } catch (err) {
    showToast("error", "Network error. Please try again.");
  }
});

