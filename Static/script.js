// 1. Contact Form (contact.html)
const contactForm = document.getElementById("contact-form");

if (contactForm) {
  contactForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submitButton = contactForm.querySelector("button[type='submit']");
    const status = document.getElementById("contact-status");
    const formData = new FormData(contactForm);
    const payload = Object.fromEntries(formData.entries());

    submitButton.disabled = true;
    status.textContent = "Sending...";

    try {
      const response = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error || "Unable to send your message.");
      }

      contactForm.reset();
      status.textContent = result.message;
    } catch (error) {
      status.textContent = error.message;
    } finally {
      submitButton.disabled = false;
    }
  });
}

// 2. Service Recommendations Form (services.html)
const recommendationForm = document.getElementById("recommendation-form");

if (recommendationForm) {
  recommendationForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submitButton = recommendationForm.querySelector(
      "button[type='submit']",
    );
    const status = document.getElementById("recommendation-status");
    const formData = new FormData(recommendationForm);
    const payload = Object.fromEntries(formData.entries());

    submitButton.disabled = true;
    status.textContent = "Sending...";

    try {
      const response = await fetch("/api/recommendations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error || "Unable to save your recommendation.");
      }

      recommendationForm.reset();
      status.textContent = result.message;
    } catch (error) {
      status.textContent = error.message;
    } finally {
      submitButton.disabled = false;
    }
  });
}

// 3. Room Booking Form (properties.html)
const bookingForm = document.getElementById("booking-form");

if (bookingForm) {
  bookingForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submitButton = bookingForm.querySelector("button[type='submit']");
    const status = document.getElementById("booking-status");
    const formData = new FormData(bookingForm);
    const payload = Object.fromEntries(formData.entries());

    submitButton.disabled = true;
    status.textContent = "Processing booking...";

    try {
      const response = await fetch("/api/bookings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error || "Unable to complete booking.");
      }

      bookingForm.reset();
      status.textContent = result.message;
    } catch (error) {
      status.textContent = error.message;
    } finally {
      submitButton.disabled = false;
    }
  });
}
