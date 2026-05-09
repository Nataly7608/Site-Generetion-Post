// ============================================================
// КЛИЕНТСКИЙ СКРИПТ — Генератор постов
// ============================================================

// Получаем элементы со страницы
var form = document.getElementById("productForm");
var generateBtn = document.getElementById("generateBtn");
var errorMsg = document.getElementById("errorMsg");
var postResult = document.getElementById("postResult");
var postContent = document.getElementById("postContent");
var copyBtn = document.getElementById("copyBtn");
var copyMsg = document.getElementById("copyMsg");
var favoriteBtn = document.getElementById("favoriteBtn");
var favoriteMsg = document.getElementById("favoriteMsg");
var publishSection = document.getElementById("publishSection");
var publishNowBtn = document.getElementById("publishNowBtn");
var scheduleTime = document.getElementById("scheduleTime");
var scheduleBtn = document.getElementById("scheduleBtn");
var publishMsg = document.getElementById("publishMsg");
var toneButtons = document.querySelectorAll(".tone-btn");
var favoritesCard = document.getElementById("favoritesCard");
var favoritesList = document.getElementById("favoritesList");
var refreshFavoritesBtn = document.getElementById("refreshFavoritesBtn");
var scheduledCard = document.getElementById("scheduledCard");
var scheduledList = document.getElementById("scheduledList");
var refreshScheduledBtn = document.getElementById("refreshScheduledBtn");

// Текущий выбранный тон
var selectedTone = "expert";


// ============================================================
// ВЫБОР ТОНА
// ============================================================
toneButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
        toneButtons.forEach(function (b) { b.classList.remove("active"); });
        btn.classList.add("active");
        selectedTone = btn.getAttribute("data-tone");
    });
});


// ============================================================
// ГЕНЕРАЦИЯ ПОСТА
// ============================================================
form.addEventListener("submit", function (e) {
    e.preventDefault();

    errorMsg.style.display = "none";
    postResult.style.display = "none";
    publishMsg.style.display = "none";
    copyMsg.style.display = "none";
    favoriteMsg.style.display = "none";

    var data = {
        name: document.getElementById("name").value,
        description: document.getElementById("description").value,
        price: document.getElementById("price").value,
        tone: selectedTone
    };

    fetch("/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    })
    .then(function (response) {
        return response.json().then(function (json) {
            return { ok: response.ok, data: json };
        });
    })
    .then(function (result) {
        if (result.ok) {
            postContent.textContent = result.data.full_post;
            postResult.style.display = "block";
            // Скролл к результату
            postResult.scrollIntoView({ behavior: "smooth", block: "start" });
            // Загружаем списки
            loadFavorites();
            loadScheduled();
        } else {
            errorMsg.textContent = result.data.error;
            errorMsg.style.display = "block";
        }
    })
    .catch(function () {
        errorMsg.textContent = "Произошла ошибка. Попробуйте ещё раз.";
        errorMsg.style.display = "block";
    });
});


// ============================================================
// КОПИРОВАНИЕ ПОСТА
// ============================================================
copyBtn.addEventListener("click", function () {
    var text = postContent.textContent;
    navigator.clipboard.writeText(text).then(function () {
        copyMsg.style.display = "block";
        setTimeout(function () { copyMsg.style.display = "none"; }, 2000);
    }).catch(function () {
        var range = document.createRange();
        range.selectNodeContents(postContent);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
        document.execCommand("copy");
        window.getSelection().removeAllRanges();
        copyMsg.style.display = "block";
        setTimeout(function () { copyMsg.style.display = "none"; }, 2000);
    });
});


// ============================================================
// ДОБАВИТЬ В ИЗБРАННОЕ
// ============================================================
favoriteBtn.addEventListener("click", function () {
    var text = postContent.textContent;
    if (!text) return;

    fetch("/favorites", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ post_text: text })
    })
    .then(function (response) { return response.json(); })
    .then(function (data) {
        if (data.success) {
            favoriteMsg.style.display = "block";
            setTimeout(function () { favoriteMsg.style.display = "none"; }, 2000);
            loadFavorites();
        } else {
            alert(data.error);
        }
    })
    .catch(function () {
        alert("Ошибка при добавлении в избранное.");
    });
});


// ============================================================
// ОПУБЛИКОВАТЬ СЕЙЧАС В ВК
// ============================================================
publishNowBtn.addEventListener("click", function () {
    var text = postContent.textContent;
    if (!text) return;

    publishNowBtn.disabled = true;
    publishNowBtn.textContent = "⏳ Публикуем...";

    fetch("/vk/publish-now", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ post_text: text })
    })
    .then(function (response) { return response.json(); })
    .then(function (data) {
        showPublishMessage(data.success, data.message);
        loadScheduled();
    })
    .catch(function () {
        showPublishMessage(false, "Ошибка сети. Проверьте подключение.");
    })
    .finally(function () {
        publishNowBtn.disabled = false;
        publishNowBtn.textContent = "🚀 Опубликовать сейчас";
    });
});


// ============================================================
// ОТЛОЖИТЬ ПУБЛИКАЦИЮ В ВК
// ============================================================
scheduleBtn.addEventListener("click", function () {
    var text = postContent.textContent;
    var timeVal = scheduleTime.value;

    if (!text) { alert("Сначала сформируйте пост."); return; }
    if (!timeVal) { alert("Выберите дату и время публикации."); return; }

    scheduleBtn.disabled = true;
    scheduleBtn.textContent = "⏳ Сохраняем...";

    fetch("/vk/schedule", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ post_text: text, schedule_datetime: timeVal })
    })
    .then(function (response) { return response.json(); })
    .then(function (data) {
        showPublishMessage(data.success, data.message);
        loadScheduled();
        scheduleTime.value = ""; // очищаем выбор времени
    })
    .catch(function () {
        showPublishMessage(false, "Ошибка сети. Проверьте подключение.");
    })
    .finally(function () {
        scheduleBtn.disabled = false;
        scheduleBtn.textContent = "⏰ Отложить публикацию";
    });
});


// ============================================================
// ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
// ============================================================

function showPublishMessage(success, message) {
    publishMsg.textContent = message;
    publishMsg.className = "publish-message " + (success ? "success" : "error");
    publishMsg.style.display = "block";
    setTimeout(function () { publishMsg.style.display = "none"; }, 5000);
}


// ============================================================
// ЗАГРУЗКА ИЗБРАННОГО
// ============================================================
function loadFavorites() {
    fetch("/favorites")
    .then(function (response) { return response.json(); })
    .then(function (data) {
        if (!data || data.length === 0) {
            favoritesCard.style.display = "none";
            return;
        }
        favoritesCard.style.display = "block";
        favoritesList.innerHTML = "";

        data.forEach(function (item) {
            var div = document.createElement("div");
            div.className = "favorite-item";

            var preview = document.createElement("pre");
            preview.className = "post-preview";
            // Показываем первые 100 символов
            preview.textContent = item.full_post.substring(0, 100) + (item.full_post.length > 100 ? "..." : "");

            var actions = document.createElement("div");
            actions.className = "item-actions";

            // Кнопка "Развернуть"
            var expandBtn = document.createElement("button");
            expandBtn.className = "btn-small";
            expandBtn.textContent = "👁️ Показать";
            expandBtn.addEventListener("click", function () {
                postContent.textContent = item.full_post;
                postResult.style.display = "block";
                postResult.scrollIntoView({ behavior: "smooth" });
            });

            // Кнопка "Удалить"
            var deleteBtn = document.createElement("button");
            deleteBtn.className = "btn-small btn-danger";
            deleteBtn.textContent = "🗑️ Удалить";
            deleteBtn.addEventListener("click", function () {
                deleteFavorite(item.id);
            });

            var meta = document.createElement("span");
            meta.className = "item-meta";
            meta.textContent = item.created_at;

            actions.appendChild(expandBtn);
            actions.appendChild(deleteBtn);
            actions.appendChild(meta);

            div.appendChild(preview);
            div.appendChild(actions);
            favoritesList.appendChild(div);
        });
    })
    .catch(function () {
        // молча игнорируем, если файла ещё нет
    });
}

function deleteFavorite(id) {
    fetch("/favorites/" + id, { method: "DELETE" })
    .then(function (response) { return response.json(); })
    .then(function () { loadFavorites(); })
    .catch(function () { alert("Ошибка при удалении."); });
}

refreshFavoritesBtn.addEventListener("click", loadFavorites);


// ============================================================
// ЗАГРУЗКА ОТЛОЖЕННЫХ ПОСТОВ
// ============================================================
function loadScheduled() {
    fetch("/scheduled")
    .then(function (response) { return response.json(); })
    .then(function (data) {
        if (!data || data.length === 0) {
            scheduledCard.style.display = "none";
            return;
        }
        scheduledCard.style.display = "block";
        scheduledList.innerHTML = "";

        data.forEach(function (item) {
            var div = document.createElement("div");
            div.className = "scheduled-item";

            var preview = document.createElement("pre");
            preview.className = "post-preview";
            preview.textContent = item.full_post.substring(0, 100) + (item.full_post.length > 100 ? "..." : "");

            var actions = document.createElement("div");
            actions.className = "item-actions";

            // Статус
            var statusClass = item.status === "published" ? "status-published" :
                              item.status === "failed" ? "status-failed" : "status-scheduled";
            var statusText = item.status === "published" ? "✅ Опубликовано" :
                             item.status === "failed" ? "❌ Ошибка" : "⏳ Запланирован";

            var status = document.createElement("span");
            status.className = "item-status " + statusClass;
            status.textContent = statusText;

            var timeInfo = document.createElement("span");
            timeInfo.className = "item-meta";
            timeInfo.textContent = "Публикация: " + item.schedule_time;

            var deleteBtn = document.createElement("button");
            deleteBtn.className = "btn-small btn-danger";
            deleteBtn.textContent = "🗑️ Удалить";
            deleteBtn.addEventListener("click", function () {
                deleteScheduled(item.id);
            });

            actions.appendChild(status);
            actions.appendChild(timeInfo);
            actions.appendChild(deleteBtn);

            div.appendChild(preview);
            div.appendChild(actions);
            scheduledList.appendChild(div);
        });
    })
    .catch(function () {});
}

function deleteScheduled(id) {
    fetch("/scheduled/" + id, { method: "DELETE" })
    .then(function (response) { return response.json(); })
    .then(function () { loadScheduled(); })
    .catch(function () { alert("Ошибка при удалении."); });
}

refreshScheduledBtn.addEventListener("click", loadScheduled);
