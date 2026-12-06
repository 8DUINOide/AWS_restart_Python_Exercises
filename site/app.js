(() => {
  const appScript = document.currentScript;
  const scriptDirectory = new URL("./", appScript.src);
  const scriptPath = decodeURIComponent(scriptDirectory.pathname).replace(/\/+$/, "");
  const sourceSite = scriptPath.endsWith("/site");
  const assetRoot = new URL(sourceSite ? "../" : "./", scriptDirectory);
  const toAssetUrl = (path) => {
    const encoded = path.split("/").map(encodeURIComponent).join("/");
    return new URL(encoded, assetRoot).href;
  };

  const year = document.querySelector("[data-year]");
  if (year) year.textContent = String(new Date().getFullYear());
  document.querySelectorAll("[data-repo-guide]").forEach((link) => {
    link.href = toAssetUrl("README.md");
  });

  if (document.body.dataset.page !== "labs") return;

  const list = document.getElementById("lab-list");
  const search = document.getElementById("lab-search");
  const categorySelect = document.getElementById("category-filter");
  const resultCount = document.getElementById("result-count");
  const initialCategory = new URLSearchParams(window.location.search).get("category") || "";

  const makeLink = (path, label, className) => {
    const anchor = document.createElement("a");
    anchor.href = toAssetUrl(path);
    anchor.textContent = label;
    if (className) anchor.className = className;
    return anchor;
  };

  function appendInstructionText(paragraph, text, kind) {
    const prefixes = {
      note: /^(?:note|tip|important|warning|caution)\s*:/i,
      result: /^(?:result|expected result|expected output|verify|check|confirm|if successful|successfully|you should (?:now )?see|you will see|you now see)\b/i,
      text: /^(?:(?:to\s+)?(?:click|choose|select|enter|type|run|use|open|create|configure|connect|launch|copy|paste|verify|check|confirm|attach|add|delete|view|install|start|stop|wait|download|upload|extract)(?:\s+[^.!?:;,\n]{0,64})?)/i,
    };
    const match = (prefixes[kind] || prefixes.text).exec(text);
    if (!match) {
      if (kind === "result") {
        const label = document.createElement("strong");
        label.className = "block-label";
        label.textContent = "Result check: ";
        paragraph.append(label, document.createTextNode(text));
      } else {
        paragraph.textContent = text;
      }
      return;
    }

    const emphasis = document.createElement("strong");
    emphasis.className = kind === "result" ? "block-label" : "";
    emphasis.textContent = match[0];
    paragraph.append(emphasis, document.createTextNode(text.slice(match[0].length)));
  }

  function renderEvidence(screenshot, lab) {
    const figure = document.createElement("figure");
    figure.className = "step-evidence";
    const link = makeLink(screenshot.path, "", "evidence-image-link");
    link.target = "_blank";
    link.rel = "noopener";
    const image = document.createElement("img");
    image.src = toAssetUrl(screenshot.path);
    image.alt = `${lab.name}: ${screenshot.caption || screenshot.name}`;
    image.loading = "lazy";
    image.decoding = "async";
    link.append(image);
    const caption = document.createElement("figcaption");
    caption.textContent = screenshot.caption || `Lab result: ${screenshot.name}`;
    figure.append(link, caption);
    return figure;
  }

  function renderInstructionBlock(block, lab) {
    const wrapper = document.createElement(block.kind === "note" ? "aside" : "div");
    wrapper.className = `instruction-block block-${block.kind}`;

    if (block.kind === "code") {
      const pre = document.createElement("pre");
      const code = document.createElement("code");
      code.textContent = block.text;
      pre.append(code);
      wrapper.append(pre);
    } else if (block.kind !== "figure" || !block.screenshots.length) {
      const paragraph = document.createElement("p");
      const text = block.kind === "figure"
        ? block.text.replace(/^Figure\s*:\s*/i, "")
        : block.text;
      appendInstructionText(paragraph, text, block.kind);
      wrapper.append(paragraph);
    }

    (block.screenshots || []).forEach((screenshot) => wrapper.append(renderEvidence(screenshot, lab)));
    return wrapper;
  }

  function renderPythonConsole(scripts) {
    if (!scripts || !scripts.length) return null;

    const workbench = document.createElement("section");
    workbench.className = "python-workbench";
    workbench.setAttribute("aria-label", "Python source and expected output");

    const topbar = document.createElement("div");
    topbar.className = "terminal-topbar";
    const dots = document.createElement("span");
    dots.className = "terminal-dots";
    dots.setAttribute("aria-hidden", "true");
    ["red", "yellow", "green"].forEach((color) => {
      const dot = document.createElement("span");
      dot.className = `terminal-dot terminal-dot-${color}`;
      dots.append(dot);
    });
    const title = document.createElement("strong");
    title.textContent = "PYTHON TERMINAL";
    topbar.append(dots, title);
    workbench.append(topbar);

    scripts.forEach((script) => {
      const terminal = document.createElement("article");
      terminal.className = "python-terminal";

      const command = document.createElement("p");
      command.className = "terminal-command";
      const prompt = document.createElement("span");
      prompt.textContent = "$";
      command.append(prompt, document.createTextNode(` python3 ${script.name}`));
      terminal.append(command);

      const panes = document.createElement("div");
      panes.className = "terminal-panes";
      [
        { heading: `SOURCE · ${script.name}`, value: script.code, className: "terminal-source" },
        { heading: script.output_label || "EXPECTED OUTPUT", value: script.expected_output || "", className: "terminal-output" },
      ].forEach((pane) => {
        const section = document.createElement("section");
        section.className = `terminal-pane ${pane.className}`;
        const heading = document.createElement("h4");
        heading.textContent = pane.heading;
        const pre = document.createElement("pre");
        const code = document.createElement("code");
        code.textContent = pane.value;
        pre.append(code);
        section.append(heading, pre);
        panes.append(section);
      });
      terminal.append(panes);

      const sourceLink = makeLink(script.path, `Download ${script.name}`, "source-download");
      sourceLink.download = script.name;
      terminal.append(sourceLink);
      workbench.append(terminal);
    });

    return workbench;
  }

  function renderGuide(lab) {
    const guide = document.createElement("details");
    guide.className = "lab-guide";
    const summary = document.createElement("summary");
    summary.textContent = `Read the guided instructions and view ${lab.screenshots.length} in-context screenshots`;
    guide.append(summary);

    const contents = document.createElement("div");
    contents.className = "guide-sections";
    const pythonConsole = renderPythonConsole(lab.scripts || []);
    if (pythonConsole) contents.append(pythonConsole);
    const sections = lab.sections || [];
    let firstTaskOpened = false;

    sections.forEach((section) => {
      const sectionDetails = document.createElement("details");
      sectionDetails.className = `lesson-section lesson-${section.kind}`;
      if (section.kind === "task" && !firstTaskOpened) {
        sectionDetails.open = true;
        firstTaskOpened = true;
      }
      const sectionSummary = document.createElement("summary");
      const screenshotCount = section.blocks.reduce((count, block) => count + (block.screenshots || []).length, 0);
      sectionSummary.textContent = screenshotCount
        ? `${section.title} (${screenshotCount} screenshots)`
        : section.title;
      sectionDetails.append(sectionSummary);
      section.blocks.forEach((block) => sectionDetails.append(renderInstructionBlock(block, lab)));
      contents.append(sectionDetails);
    });

    if (!sections.length) {
      const empty = document.createElement("p");
      empty.className = "empty-state";
      empty.textContent = "No text instructions were found for this lab. Its screenshots are listed below.";
      contents.append(empty);
      lab.screenshots.forEach((screenshot) => contents.append(renderEvidence({ ...screenshot, caption: `Lab result: ${screenshot.name}` }, lab)));
    }

    const sourceLinks = document.createElement("div");
    sourceLinks.className = "original-source";
    lab.instructions.forEach((file) => {
      const link = makeLink(file.path, `Download original instructions: ${file.name}`, "source-download");
      link.download = file.name;
      sourceLinks.append(link);
    });
    contents.append(sourceLinks);
    guide.append(contents);
    return guide;
  }

  function renderLabs(labs) {
    const query = search.value.trim().toLocaleLowerCase();
    const category = categorySelect.value;
    const visible = labs.filter((lab) => {
      const haystack = `${lab.category} ${lab.name} ${lab.path}`.toLocaleLowerCase();
      return (!query || haystack.includes(query)) && (!category || lab.category === category);
    });

    list.replaceChildren();
    resultCount.textContent = `${visible.length} of ${labs.length} labs`;

    if (!visible.length) {
      const empty = document.createElement("p");
      empty.className = "empty-state";
      empty.textContent = "No labs match those filters. Try another word or category.";
      list.append(empty);
      return;
    }

    visible.forEach((lab) => {
      const article = document.createElement("article");
      article.className = "lab-card";
      const headingRow = document.createElement("div");
      headingRow.className = "lab-heading";
      const titleWrap = document.createElement("div");
      const categoryLabel = document.createElement("p");
      categoryLabel.className = "eyebrow";
      categoryLabel.textContent = lab.category;
      const heading = document.createElement("h2");
      heading.textContent = lab.name;
      titleWrap.append(categoryLabel, heading);
      const count = document.createElement("span");
      count.className = "asset-count";
      count.textContent = `${lab.instructions.length} instructions, ${lab.screenshots.length} screenshots`;
      headingRow.append(titleWrap, count);
      article.append(headingRow);

      article.append(renderGuide(lab));

      list.append(article);
    });
  }

  const manifestPromise = window.LABS_MANIFEST
    ? Promise.resolve(window.LABS_MANIFEST)
    : window.location.protocol === "file:"
      ? Promise.reject(new Error("The local index script is missing. Rebuild with py -3 scripts/build_site.py, then open site/labs.html."))
      : fetch("./data/labs-manifest.json").then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      });

  manifestPromise
    .then((manifest) => {
      manifest.categories.forEach((item) => {
        const option = document.createElement("option");
        option.value = item.name;
        option.textContent = item.name;
        categorySelect.append(option);
      });
      if (manifest.categories.some((item) => item.name === initialCategory)) {
        categorySelect.value = initialCategory;
      }
      search.addEventListener("input", () => renderLabs(manifest.labs));
      categorySelect.addEventListener("change", () => renderLabs(manifest.labs));
      renderLabs(manifest.labs);
    })
    .catch((error) => {
      list.replaceChildren();
      const message = document.createElement("p");
      message.className = "empty-state error-state";
      message.textContent = `The lab index could not be loaded. ${error.message}`;
      list.append(message);
      resultCount.textContent = "Index unavailable";
    });
})();
