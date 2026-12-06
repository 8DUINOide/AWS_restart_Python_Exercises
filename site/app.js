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

  function plainInstructionText(text) {
    return text
      .replace(/(\*\*|__)([\s\S]*?)\1/g, "$2")
      .replace(/`([^`]+)`/g, "$1");
  }

  function appendTextWithBreaks(parent, text) {
    text.split("\n").forEach((line, index) => {
      if (index) parent.append(document.createElement("br"));
      if (line) parent.append(document.createTextNode(line));
    });
  }

  function appendInlineMarkup(parent, text) {
    const markup = /(\*\*|__)([\s\S]*?)\1|`([^`]+)`/g;
    let cursor = 0;
    let match;
    while ((match = markup.exec(text)) !== null) {
      appendTextWithBreaks(parent, text.slice(cursor, match.index));
      if (match[2] !== undefined) {
        const emphasis = document.createElement("strong");
        emphasis.textContent = match[2];
        parent.append(emphasis);
      } else {
        const inlineCode = document.createElement("code");
        inlineCode.textContent = match[3];
        parent.append(inlineCode);
      }
      cursor = match.index + match[0].length;
    }
    appendTextWithBreaks(parent, text.slice(cursor));
  }

  function appendInstructionText(paragraph, text, kind) {
    const plain = plainInstructionText(text).trim();
    if (kind === "result") {
      const labelMatch = /^(result(?:\s+check)?|expected result|expected output)\s*:\s*/i.exec(plain);
      const label = document.createElement("strong");
      label.className = "block-label";
      if (labelMatch) {
        label.textContent = `${plain.slice(0, labelMatch[0].length).trim()} `;
        paragraph.append(label);
        appendInlineMarkup(paragraph, plain.slice(labelMatch[0].length));
      } else {
        label.textContent = "Result check: ";
        paragraph.append(label);
        appendInlineMarkup(paragraph, plain);
      }
      return;
    }

    if (kind === "note") {
      const noteMatch = /^(note|tip|important|warning|caution)\s*:\s*/i.exec(plain);
      if (noteMatch) {
        const label = document.createElement("strong");
        label.textContent = `${noteMatch[1]}: `;
        paragraph.append(label);
        appendInlineMarkup(paragraph, plain.slice(noteMatch[0].length));
      } else {
        appendInlineMarkup(paragraph, plain);
      }
      return;
    }

    const actionStart = /^(?:to\s+)?(?:click|choose|select|enter|type|run|use|open|create|configure|connect|launch|copy|paste|verify|check|confirm|attach|add|delete|view|install|start|stop|wait|download|upload|extract|save|write|print|execute)\b/i;
    if (actionStart.test(plain)) {
      const sentenceEnd = /[.!?](?=\s|$)/.exec(plain);
      const end = sentenceEnd ? sentenceEnd.index + 1 : (plain.indexOf("\n") < 0 ? plain.length : plain.indexOf("\n"));
      const emphasis = document.createElement("strong");
      emphasis.textContent = plain.slice(0, end);
      paragraph.append(emphasis);
      appendInlineMarkup(paragraph, plain.slice(end));
      return;
    }

    appendInlineMarkup(paragraph, text);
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

      const guide = renderGuide(lab);
      guide.addEventListener("toggle", () => {
        article.classList.toggle("lab-card-open", guide.open);
      });
      article.append(guide);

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
