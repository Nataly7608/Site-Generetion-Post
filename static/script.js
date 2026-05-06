// ============================================================
// КЛИЕНТСКИЙ СКРИПТ — Генератор постов
// ============================================================

// Получаем элементы со страницы
const form = document.getElementById("productForm");         // форма ввода
const generateBtn = document.getElementById("generateBtn");  // кнопка "Сформировать"
const errorMsg = document.getElementById("errorMsg");        // блок ошибки
const postResult = document.getElementById("postResult");    // блок результата
const postContent = document.getElementById("postContent");  // текст поста
const copyBtn = document.getElementById("copyBtn");          // кнопка "Скопировать"
const copyMsg = document.getElementById("copyMsg");          // сообщение "Пост скопирован"
const toneButtons = document.querySelectorAll(".tone-btn");  // кнопки выбора тона

// Текущий выбранный тон (по умолчанию — экспертный)
let selectedTone = "expert";


// ============================================================
// ОБРАБОТКА КНОПОК ВЫБОРА ТОНА
// При клике — переключаем активную кнопку и запоминаем тон
// ============================================================
toneButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
        // Убираем класс "active" у всех кнопок
        toneButtons.forEach(function (b) { b.classList.remove("active"); });
        // Добавляем "active" нажатой кнопке
        btn.classList.add("active");
        // Запоминаем выбранный тон
        selectedTone = btn.getAttribute("data-tone");
    });
});


// ============================================================
// ОТПРАВКА ФОРМЫ — генерация поста
// ============================================================
form.addEventListener("submit", function (e) {
    e.preventDefault(); // Предотвращаем стандартную отправку формы

    // Скрываем предыдущие ошибки и результаты
    errorMsg.style.display = "none";
    postResult.style.display = "none";

    // Собираем данные из полей формы
    var data = {
        name: document.getElementById("name").value,
        description: document.getElementById("description").value,
        price: document.getElementById("price").value,
        tone: selectedTone
    };

    // Отправляем POST-запрос на сервер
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
            // Успех — показываем готовый пост
            postContent.textContent = result.data.full_post;
            postResult.style.display = "block";
            // Прокручиваем к результату
            postResult.scrollIntoView({ behavior: "smooth", block: "start" });
        } else {
            // Ошибка (например, не заполнено описание)
            errorMsg.textContent = result.data.error;
            errorMsg.style.display = "block";
        }
    })
    .catch(function () {
        // Сетевая ошибка
        errorMsg.textContent = "Произошла ошибка. Попробуйте ещё раз.";
        errorMsg.style.display = "block";
    });
});


// ============================================================
// КОПИРОВАНИЕ ПОСТА В БУФЕР ОБМЕНА
// ============================================================
copyBtn.addEventListener("click", function () {
    var text = postContent.textContent;

    // Используем современный Clipboard API
    navigator.clipboard.writeText(text).then(function () {
        // Показываем сообщение "Пост скопирован"
        copyMsg.style.display = "block";
        // Скрываем через 2 секунды
        setTimeout(function () {
            copyMsg.style.display = "none";
        }, 2000);
    }).catch(function () {
        // Fallback для старых браузеров — выделяем текст вручную
        var range = document.createRange();
        range.selectNodeContents(postContent);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
        document.execCommand("copy");
        window.getSelection().removeAllRanges();

        copyMsg.style.display = "block";
        setTimeout(function () {
            copyMsg.style.display = "none";
        }, 2000);
    });
});
