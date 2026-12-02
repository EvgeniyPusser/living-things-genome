// Версия 0.7 — Множественные взаимосвязанные возможности
class CloudDNA {
    constructor() {
        this.id = "LT-DNA-" + Date.now().toString(36).toUpperCase();

        // Основной геном — содержит не значения, а параметры распределений и правил
        this.core = {
            compactness: 0.62,
            complexity: 0.78,
            openness: 0.45,
            adaptability: 0.71,

            // Модули содержат пространство возможностей
            stairs: {
                countOptions: [1, 2, 3],
                steepnessRange: [25, 42],
                positionBias: 0.6,
                materialTendency: ["wood", "concrete", "metal"]
            },
            layout: {
                roomCountRange: [4, 9],
                connectivity: 0.75,
                naturalLightPriority: 0.82
            },
            structure: {
                spanPreference: 0.65,
                materialBias: ["timber", "concrete", "hybrid"]
            },
            systems: {
                electrical: { outletsPerRoom: 6.2, smartBias: 0.7 },
                lighting: { naturalRatio: 0.68, artificialStyle: "warm" },
                ventilation: { passivePriority: 0.75 }
            }
        };

        this.regulatoryState = {};
        this.hierarchicalAwareness = {
            self: 1.0,
            building: 0.85,
            street: 0.65,
            district: 0.45,
            city: 0.28,
            noosphere: 0.12
        };
        this.accumulatedExperience = [];
        this.isEmbodied = false;
        this.fateActivated = false;
    }

    embody(conditions = {}) {
        if (this.isEmbodied) return false;

        this.isEmbodied = true;
        this.fateActivated = true;
        this.regulatoryState = this.activateRegulatoryLayer(conditions);
        this.recordExperience("Embodiment", "Судьба активирована. Началось согласование всех систем.");
        return true;
    }

    activateRegulatoryLayer(conditions) {
        const rs = {};

        // Регуляторный слой выбирает конкретные варианты из пространства возможностей
        rs.stairsCount = this.core.stairs.countOptions[
            Math.min(this.core.stairs.countOptions.length - 1,
                Math.floor(this.core.stairs.countOptions.length * this.core.complexity))
        ];
        rs.stairSteepness = this.core.stairs.steepnessRange[0] +
            (this.core.stairs.steepnessRange[1] - this.core.stairs.steepnessRange[0]) *
            (1 - this.core.openness);
        rs.roomCount = Math.round(this.core.layout.roomCountRange[0] +
            (this.core.layout.roomCountRange[1] - this.core.layout.roomCountRange[0]) *
            this.core.complexity);

        // Здесь будут сотни других параметров...
        return rs;
    }

    recordExperience(event, note) {
        this.accumulatedExperience.unshift({
            time: new Date().toLocaleTimeString('ru-RU'),
            event: event,
            note: note,
            regulatorySnapshot: { ...this.regulatoryState }
        });
    }
}
