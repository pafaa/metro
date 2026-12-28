(() => {
    const form = document.querySelector("#route-form");
    const originSelect = document.querySelector("#origin");
    const destinationSelect = document.querySelector("#destination");
    const findButton = document.querySelector("#find-route");
    const message = document.querySelector("#form-message");
    const resultPanel = document.querySelector("#route-result");
    const routeSummary = document.querySelector("#route-summary");
    const stationList = document.querySelector("#station-list");
    const instructionList = document.querySelector("#instruction-list");
    const lineChips = document.querySelector("#line-chips");

    function addOption(select, station) {
        const option = document.createElement("option");
        option.value = station.id;
        option.textContent = station.label;
        select.append(option);
    }

    function addMetric(container, label, value) {
        const card = document.createElement("div");
        card.className = "metric-card";
        const title = document.createElement("span");
        title.textContent = label;
        const strong = document.createElement("strong");
        strong.textContent = value;
        card.append(title, strong);
        container.append(card);
    }

    function renderNetwork(network) {
        network.stations.forEach(station => {
            addOption(originSelect, station);
            addOption(destinationSelect, station);
        });

        const metrics = document.querySelector("#network-metrics");
        metrics.replaceChildren();
        addMetric(metrics, "تعداد ایستگاه‌ها", network.stations.length);
        addMetric(metrics, "تعداد خطوط", network.lines.length);
        addMetric(
            metrics,
            "قطر شبکه",
            network.center.connected ? network.center.diameter : "ناهمبند"
        );

        if (network.center.connected) {
            addMetric(
                metrics,
                "ایستگاه مرکزی",
                network.center.centers.map(item => item.label).join("، ")
            );
        } else {
            addMetric(metrics, "تعداد مؤلفه‌ها", network.center.components);
        }

        const lines = document.querySelector("#line-list");
        network.lines.forEach(line => {
            const row = document.createElement("div");
            row.className = "line-row";
            const name = document.createElement("strong");
            name.textContent = line.label;
            const count = document.createElement("small");
            count.textContent = line.stations.length + " ایستگاه";
            row.append(name, count);
            lines.append(row);
        });

        const interchanges = document.querySelector("#interchange-list");
        if (network.interchanges.length === 0) {
            interchanges.textContent = "ایستگاه تعویض خطی ثبت نشده است.";
        } else {
            network.interchanges.forEach(item => {
                const row = document.createElement("div");
                row.className = "interchange-row";
                const name = document.createElement("strong");
                name.textContent = item.label;
                const lineNames = document.createElement("small");
                lineNames.textContent = item.lines.join("، ");
                row.append(name, lineNames);
                interchanges.append(row);
            });
        }
    }

    function renderRoute(route) {
        routeSummary.replaceChildren();
        const summaryItems = [
            ["مبدأ", route.origin.label],
            ["مقصد", route.destination.label],
            ["تعداد ایستگاه", route.station_count],
            ["تعداد حرکت", route.edge_count]
        ];
        if (route.transfer_count !== null) {
            summaryItems.push(["تعداد تعویض", route.transfer_count]);
        }

        summaryItems.forEach(([label, value]) => {
            const pill = document.createElement("div");
            pill.className = "summary-pill";
            pill.textContent = label + ": " + value;
            routeSummary.append(pill);
        });

        stationList.replaceChildren();
        route.stations.forEach(station => {
            const item = document.createElement("li");
            const dot = document.createElement("span");
            dot.className = "station-dot";
            const name = document.createElement("span");
            name.textContent = station.label;
            item.append(dot, name);
            stationList.append(item);
        });

        instructionList.replaceChildren();
        route.instructions.forEach(instruction => {
            const item = document.createElement("li");
            item.textContent = instruction;
            instructionList.append(item);
        });

        lineChips.replaceChildren();
        route.lines.forEach(line => {
            const chip = document.createElement("span");
            chip.className = "line-chip";
            chip.textContent = line.label;
            lineChips.append(chip);
        });

        resultPanel.hidden = false;
        resultPanel.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    async function loadNetwork() {
        try {
            const response = await fetch("/api/network");
            if (!response.ok) throw new Error("دریافت اطلاعات شبکه ناموفق بود.");
            const network = await response.json();
            renderNetwork(network);
        } catch (error) {
            document.querySelector("#network-metrics").textContent = error.message;
        }
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();
        message.textContent = "";
        resultPanel.hidden = true;

        if (!originSelect.value || !destinationSelect.value) {
            message.textContent = "لطفاً ایستگاه مبدأ و مقصد را انتخاب کنید.";
            return;
        }

        if (originSelect.value === destinationSelect.value) {
            message.textContent = "مبدأ و مقصد باید متفاوت باشند.";
            return;
        }

        const selectedMode = form.querySelector('input[name="mode"]:checked').value;
        findButton.disabled = true;
        findButton.querySelector("span").textContent = "در حال محاسبه...";

        try {
            const response = await fetch("/api/route", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    origin: originSelect.value,
                    destination: destinationSelect.value,
                    mode: selectedMode
                })
            });
            const payload = await response.json();
            if (!response.ok) throw new Error(payload.error || "خطا در محاسبه مسیر");
            if (!payload.found) throw new Error(payload.message);
            renderRoute(payload);
        } catch (error) {
            message.textContent = error.message;
        } finally {
            findButton.disabled = false;
            findButton.querySelector("span").textContent = "محاسبه مسیر";
        }
    });

    document.querySelector("#swap-stations").addEventListener("click", () => {
        const origin = originSelect.value;
        originSelect.value = destinationSelect.value;
        destinationSelect.value = origin;
    });

    loadNetwork();
})();
