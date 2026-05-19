/*
 * django-matrix: matrix_widget.js
 *
 * Discovers every `.dm-matrix` wrapper, attaches +/- row/col handlers,
 * and serialises the table into the hidden JSON input before the form
 * containing it is submitted. Per-instance config is read from data-*
 * attributes on the wrapper.
 *
 * No build step. No global pollution. Safe to load on any page.
 */
(function () {
    "use strict";

    var initialised = new WeakSet();

    function intOrNull(value) {
        if (value === null || value === undefined || value === "") return null;
        var n = parseInt(value, 10);
        return Number.isFinite(n) ? n : null;
    }

    function readConfig(wrapper) {
        return {
            cellType: wrapper.getAttribute("data-cell-type") || "number",
            minRows: intOrNull(wrapper.getAttribute("data-min-rows")) || 1,
            maxRows: intOrNull(wrapper.getAttribute("data-max-rows")),
            minCols: intOrNull(wrapper.getAttribute("data-min-cols")) || 1,
            maxCols: intOrNull(wrapper.getAttribute("data-max-cols")),
        };
    }

    function getBody(wrapper) {
        return wrapper.querySelector(".dm-matrix__table tbody");
    }

    function countCols(body) {
        var first = body.querySelector("tr");
        return first ? first.children.length : 0;
    }

    function countRows(body) {
        return body.querySelectorAll("tr").length;
    }

    function makeCell(cellType) {
        var td = document.createElement("td");
        td.className = "dm-matrix__cell-wrap";
        var input = document.createElement("input");
        input.type = cellType;
        input.className = "dm-matrix__cell";
        input.value = "";
        td.appendChild(input);
        return td;
    }

    function makeRow(cellType, cols) {
        var tr = document.createElement("tr");
        tr.className = "dm-matrix__row";
        for (var c = 0; c < cols; c++) tr.appendChild(makeCell(cellType));
        return tr;
    }

    function readMatrix(wrapper) {
        var cfg = readConfig(wrapper);
        var rows = wrapper.querySelectorAll(".dm-matrix__row");
        var out = [];
        for (var r = 0; r < rows.length; r++) {
            var inputs = rows[r].querySelectorAll(".dm-matrix__cell");
            var row = [];
            for (var c = 0; c < inputs.length; c++) {
                var raw = inputs[c].value;
                if (cfg.cellType === "number") {
                    if (raw === "" || raw === null) {
                        row.push(null);
                    } else {
                        var n = Number(raw);
                        row.push(Number.isFinite(n) ? n : null);
                    }
                } else {
                    row.push(raw);
                }
            }
            out.push(row);
        }
        return out;
    }

    function syncButtons(wrapper) {
        var cfg = readConfig(wrapper);
        var body = getBody(wrapper);
        if (!body) return;
        var rows = countRows(body);
        var cols = countCols(body);
        var btns = wrapper.querySelectorAll(".dm-matrix__btn");
        for (var i = 0; i < btns.length; i++) {
            var btn = btns[i];
            var act = btn.getAttribute("data-action");
            var hide = false;
            if (act === "add-row") hide = cfg.maxRows !== null && rows >= cfg.maxRows;
            else if (act === "remove-row") hide = rows <= cfg.minRows;
            else if (act === "add-col") hide = cfg.maxCols !== null && cols >= cfg.maxCols;
            else if (act === "remove-col") hide = cols <= cfg.minCols;
            if (hide) btn.setAttribute("hidden", "");
            else btn.removeAttribute("hidden");
        }
    }

    function addRow(wrapper) {
        var cfg = readConfig(wrapper);
        var body = getBody(wrapper);
        if (!body) return;
        if (cfg.maxRows !== null && countRows(body) >= cfg.maxRows) return;
        var cols = countCols(body) || cfg.minCols;
        body.appendChild(makeRow(cfg.cellType, cols));
        syncButtons(wrapper);
    }

    function removeRow(wrapper) {
        var cfg = readConfig(wrapper);
        var body = getBody(wrapper);
        if (!body) return;
        if (countRows(body) <= cfg.minRows) return;
        var rows = body.querySelectorAll("tr");
        body.removeChild(rows[rows.length - 1]);
        syncButtons(wrapper);
    }

    function addCol(wrapper) {
        var cfg = readConfig(wrapper);
        var body = getBody(wrapper);
        if (!body) return;
        if (cfg.maxCols !== null && countCols(body) >= cfg.maxCols) return;
        var rows = body.querySelectorAll("tr");
        for (var i = 0; i < rows.length; i++) rows[i].appendChild(makeCell(cfg.cellType));
        syncButtons(wrapper);
    }

    function removeCol(wrapper) {
        var cfg = readConfig(wrapper);
        var body = getBody(wrapper);
        if (!body) return;
        if (countCols(body) <= cfg.minCols) return;
        var rows = body.querySelectorAll("tr");
        for (var i = 0; i < rows.length; i++) {
            var cells = rows[i].children;
            if (cells.length > 0) rows[i].removeChild(cells[cells.length - 1]);
        }
        syncButtons(wrapper);
    }

    function attach(wrapper) {
        if (initialised.has(wrapper)) return;
        initialised.add(wrapper);

        wrapper.addEventListener("click", function (event) {
            var btn = event.target.closest(".dm-matrix__btn");
            if (!btn || !wrapper.contains(btn)) return;
            event.preventDefault();
            var act = btn.getAttribute("data-action");
            if (act === "add-row") addRow(wrapper);
            else if (act === "remove-row") removeRow(wrapper);
            else if (act === "add-col") addCol(wrapper);
            else if (act === "remove-col") removeCol(wrapper);
        });

        var form = wrapper.closest("form");
        if (form && !form.__dmMatrixHooked) {
            form.__dmMatrixHooked = true;
            form.addEventListener("submit", function () {
                var wrappers = form.querySelectorAll(".dm-matrix");
                for (var i = 0; i < wrappers.length; i++) {
                    var w = wrappers[i];
                    var hidden = w.querySelector('input[data-role="matrix-value"]');
                    if (hidden) hidden.value = JSON.stringify(readMatrix(w));
                }
            });
        }

        syncButtons(wrapper);
    }

    function scan(root) {
        var nodes = (root || document).querySelectorAll(".dm-matrix");
        for (var i = 0; i < nodes.length; i++) attach(nodes[i]);
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", function () { scan(document); });
    } else {
        scan(document);
    }

    // Django admin inlines clone widget HTML on the fly; pick those up too.
    if (typeof MutationObserver !== "undefined") {
        new MutationObserver(function (mutations) {
            for (var i = 0; i < mutations.length; i++) {
                var added = mutations[i].addedNodes;
                for (var j = 0; j < added.length; j++) {
                    var node = added[j];
                    if (node.nodeType !== 1) continue;
                    if (node.classList && node.classList.contains("dm-matrix")) attach(node);
                    else scan(node);
                }
            }
        }).observe(document.documentElement, { childList: true, subtree: true });
    }
})();
