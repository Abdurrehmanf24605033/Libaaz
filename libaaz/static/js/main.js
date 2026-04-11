/*=============== SHOW MENU ===============*/
const navMenu = document.getElementById("nav-menu"),
  navToggle = document.getElementById("nav-toggle"),
  navClose = document.getElementById("nav-close");

/*===== Menu Show =====*/
/* Validate if constant exists */
if (navToggle) {
  navToggle.addEventListener("click", () => {
    navMenu.classList.add("show-menu");
  });
}

/*===== Hide Show =====*/
/* Validate if constant exists */
if (navClose) {
  navClose.addEventListener("click", () => {
    navMenu.classList.remove("show-menu");
  });
}

/*=============== IMAGE GALLERY ===============*/
function imgGallery() {
  const mainImg = document.querySelector(".details__img"),
    smallImg = document.querySelectorAll(".details__small-img");

  smallImg.forEach((img) => {
    img.addEventListener("click", function () {
      mainImg.src = this.src;
    });
  });
}

imgGallery();

/*=============== SWIPER CATEGORIES ===============*/
let swiperCategories = new Swiper(".categories__container", {
  spaceBetween: 24,
  loop: true,
  navigation: {
    nextEl: ".categories__nav .swiper-button-next",
    prevEl: ".categories__nav .swiper-button-prev",
  },

  breakpoints: {
    350: {
      slidesPerView: 2,
      spaceBetween: 24,
    },
    768: {
      slidesPerView: 3,
      spaceBetween: 24,
    },
    992: {
      slidesPerView: 4,
      spaceBetween: 24,
    },
    1200: {
      slidesPerView: 5,
      spaceBetween: 24,
    },
    1400: {
      slidesPerView: 6,
      spaceBetween: 24,
    },
  },
});

/*=============== SWIPER PRODUCTS ===============*/
let swiperProducts = new Swiper(".new__container", {
  spaceBetween: 24,
  loop: true,
  navigation: {
    nextEl: "#newNext",
    prevEl: "#newPrev",
  },
  slidesPerView: 1,
  breakpoints: {
    576: {
      slidesPerView: 2,
      spaceBetween: 24,
    },
    992: {
      slidesPerView: 3,
      spaceBetween: 24,
    },
    1200: {
      slidesPerView: 4,
      spaceBetween: 24,
    },
  },
});

/*=============== PRODUCT IMAGE LOADER ===============*/
(function () {
  const LOADER_SVG =
    '<svg viewBox="0 0 80 54" xmlns="http://www.w3.org/2000/svg">' +
      '<path class="inf-path" d="' +
        'M40,27 ' +
        'C40,18 33,11 24,11 ' +
        'C15,11 8,18 8,27 ' +
        'C8,36 15,43 24,43 ' +
        'C33,43 40,36 40,27 ' +
        'C40,18 47,11 56,11 ' +
        'C65,11 72,18 72,27 ' +
        'C72,36 65,43 56,43 ' +
        'C47,43 40,36 40,27Z' +
      '"/>' +
    '</svg>';

  function attachLoader(imgWrap) {
    if (imgWrap.querySelector('.img-loader')) return;

    var loader = document.createElement('div');
    loader.className = 'img-loader';
    loader.innerHTML = LOADER_SVG;
    imgWrap.appendChild(loader);

    // Find the default (first) img inside this wrap
    var img = imgWrap.querySelector('.product__img.default');
    if (!img) img = imgWrap.querySelector('img');
    if (!img) return;

    function dismiss() {
      loader.classList.add('loaded');
      setTimeout(function () { loader.remove(); }, 350);
    }

    if (img.complete && img.naturalWidth > 0) {
      dismiss();
    } else {
      img.addEventListener('load', dismiss, { once: true });
      img.addEventListener('error', dismiss, { once: true });
    }
  }

  function initLoaders() {
    document.querySelectorAll('.product__images').forEach(attachLoader);
  }

  // Run on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initLoaders);
  } else {
    initLoaders();
  }

  // Also watch for dynamically added cards (tab switches, swiper, etc.)
  var observer = new MutationObserver(function (mutations) {
    mutations.forEach(function (m) {
      m.addedNodes.forEach(function (node) {
        if (node.nodeType !== 1) return;
        if (node.matches && node.matches('.product__images')) {
          attachLoader(node);
        } else if (node.querySelectorAll) {
          node.querySelectorAll('.product__images').forEach(attachLoader);
        }
      });
    });
  });
  observer.observe(document.body, { childList: true, subtree: true });
})();

/*=============== PRODUCTS TABS ===============*/
const tabs = document.querySelectorAll("[data-target]"),
  tabsContents = document.querySelectorAll("[content]");

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    const target = document.querySelector(tab.dataset.target);

    tabsContents.forEach((tabsContent) => {
      tabsContent.classList.remove("active-tab");
    });

    target.classList.add("active-tab");

    tabs.forEach((tab) => {
      tab.classList.remove("active-tab");
    });

    tab.classList.add("active-tab");
  });
});
