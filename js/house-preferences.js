'use strict';
(() => {
    const read = (key, fallback) => { try { return localStorage.getItem(key) || fallback; } catch { return fallback; } };
    let language = read('house-language', 'ru') === 'en' ? 'en' : 'ru';
    let theme = read('house-theme', 'light') === 'dark' ? 'dark' : 'light';
    const save = (key, value) => { try { localStorage.setItem(key, value); } catch {} };
    const translations = {
        'Геном дороги ↗': 'Road genome ↗',
        'АРХИТЕКТУРА КАК ЖИВАЯ СИСТЕМА': 'ARCHITECTURE AS A LIVING SYSTEM',
        'Дом начинается': 'A home begins', 'с возможностей': 'with possibilities',
        'Геном задаёт пространство решений. Воплощение связывает их в одну структуру — и начинает историю дома.': 'The genome defines a space of solutions. Embodiment brings them into one structure — and begins the story of a home.',
        '● Пространство возможностей': '● A space of possibilities',
        '● Дом воплощён · судьба активна': '● Home embodied · fate activated',
        '↻ Новый геном': '↻ New genome', 'Основной геном': 'Core genome',
        'Настройте характер будущего дома.': 'Shape the character of your future home.',
        'После воплощения параметры фиксируются. Новый геном начинает новую историю.': 'Embodiment fixes the parameters. A new genome starts a new story.',
        'Воплотить дом': 'Embody home', 'Дом воплощён': 'Home embodied',
        'Пространственная организация': 'Spatial organization', 'ПОТЕНЦИАЛ': 'POTENTIAL', 'ВОПЛОЩЕНИЕ': 'EMBODIED',
        'Один из возможных вариантов': 'One possible configuration',
        'Выбранная организация пространства': 'Selected spatial configuration', 'СЕВЕР ↑': 'NORTH ↑',
        'Жилые пространства': 'Living spaces', 'Служебные зоны': 'Service spaces', 'Схема · без масштаба': 'Diagram · not to scale',
        'Концептуальная визуализация генома; геометрия, проходы и строительные нормы не рассчитываются.': 'Conceptual genome visualization; geometry, circulation and building codes are not calculated.',
        'Взаимосвязанные возможности': 'Interconnected possibilities', 'Модули одного организма': 'Modules of one organism',
        'Иерархия осознания': 'Hierarchy of awareness', 'Дом существует в контексте большего целого.': 'A home exists within a larger whole.',
        'Накопленный опыт': 'Accumulated experience', 'СОБЫТИЙ': 'EVENTS',
        'Облако возможностей → воплощение → опыт': 'Cloud of possibilities → embodiment → experience',
        'Экспериментальная модель': 'Experimental model',
        'Компактность': 'Compactness', 'Сложность': 'Complexity', 'Открытость': 'Openness', 'Адаптивность': 'Adaptability',
        'От свободной композиции к плотному объёму': 'From a loose composition to a compact volume',
        'Больше помещений и связей между ними': 'More rooms and connections between them',
        'От камерных комнат к общим пространствам': 'From intimate rooms to shared spaces',
        'Потенциал будущих изменений структуры': 'Potential for future structural changes',
        'Кухня и столовая': 'Kitchen and dining', 'Гостиная': 'Living room', 'Спальня': 'Bedroom', 'Кабинет': 'Study',
        'Детская': 'Children’s room', 'Гостевая': 'Guest room', 'Мастерская': 'Workshop', 'Ванная': 'Bathroom', 'Техническая': 'Utility room',
        'служебная зона': 'service space', 'жилое пространство': 'living space',
        'помещений': 'rooms', 'лестницы': 'staircases', 'наклон лестниц': 'stair slope', 'вариант': 'preview',
        'Лестницы': 'Stairs', 'Количество': 'Count', 'Наклон': 'Slope', 'Дерево · бетон · металл': 'Wood · concrete · metal',
        'Планировка': 'Layout', 'Комнаты': 'Rooms', 'Связность': 'Connectivity', 'Приоритет дневного света': 'Daylight priority',
        'Конструкция': 'Structure', 'Большие пролёты': 'Large spans', 'Древесина · бетон · гибрид': 'Timber · concrete · hybrid',
        'Потенциал адаптации': 'Adaptation potential', 'Инженерные системы': 'Building systems',
        'Розетки на комнату': 'Outlets per room', 'ориентир': 'target', 'Естественный свет': 'Natural light', 'Пассивная вентиляция': 'Passive ventilation',
        'Самость': 'Self', 'Дом': 'Home', 'Улица': 'Street', 'Район': 'District', 'Город': 'City', 'Ноосфера': 'Noosphere',
        'История ещё не началась.': 'The story has not begun yet.', 'Воплотите дом, чтобы активировать судьбу.': 'Embody the home to activate its fate.',
        'Воплощение дома': 'Home embodiment', 'Судьба активирована. Началось согласование всех систем.': 'Fate activated. Coordination of all systems has begun.'
    };
    const phrases = Object.keys(translations).sort((a, b) => b.length - a.length);
    const pattern = new RegExp(phrases.map(s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'g');
    const originals = new WeakMap();
    function apply() {
        document.documentElement.lang = language;
        document.documentElement.dataset.theme = theme;
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) {
            if (['SCRIPT', 'STYLE', 'BUTTON'].includes(node.parentElement.tagName) && node.parentElement.closest('#language-toggle, #theme-toggle, script, style')) continue;
            const stored = originals.get(node);
            const source = stored && stored.last === node.nodeValue ? stored.source : node.nodeValue;
            const translated = language === 'en' ? source.replace(pattern, match => translations[match]) : source;
            originals.set(node, { source, last: translated });
            node.nodeValue = translated;
        }
        const langButton = document.getElementById('language-toggle');
        langButton.textContent = language === 'ru' ? 'EN' : 'RU';
        langButton.setAttribute('aria-label', language === 'ru' ? 'Switch to English' : 'Переключить на русский');
        const themeButton = document.getElementById('theme-toggle');
        themeButton.textContent = theme === 'light' ? (language === 'ru' ? '☾ Тёмная' : '☾ Dark') : (language === 'ru' ? '☀ Светлая' : '☀ Light');
        themeButton.setAttribute('aria-pressed', String(theme === 'dark'));
        document.getElementById('plan').setAttribute('aria-label', language === 'ru' ? 'Концептуальная схема помещений' : 'Conceptual room layout');
    }
    document.getElementById('language-toggle').addEventListener('click', () => { language = language === 'ru' ? 'en' : 'ru'; save('house-language', language); apply(); });
    document.getElementById('theme-toggle').addEventListener('click', () => { theme = theme === 'light' ? 'dark' : 'light'; save('house-theme', theme); apply(); });
    window.housePreferences = { apply };
})();
