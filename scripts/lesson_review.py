"""Publication-time cleanup for lesson-plan pages.

The Google Drive files remain the source records. This module removes export
scaffolding from their rendered HTML and supplies concise lesson-focus fields
where the source template left them blank.
"""
import difflib
import html
import re

LESSON_FIELDS = {
  "1mujcRDNR-aoIgl3hZfxebMTM8Z9W9dDfj3q4U0PnGeA": {
    "focus": "This lesson introduces electricity and charge through familiar sources and devices, simple circuit symbols, and demonstrations.",
    "aims": [
      "Identify familiar electrical sources and devices.",
      "Describe charge in an atom and use observations from the demonstrations to discuss how charge can affect objects."
    ]
  },
  "1A09askObeboxbW_kWiCry0zHIOwB2ubi_MOUyTeYrsM": {
    "focus": "This lesson introduces electricity and charge through familiar sources and devices, simple circuit symbols, and demonstrations.",
    "aims": [
      "Identify familiar electrical sources and devices.",
      "Describe charge in an atom and use observations from the demonstrations to discuss how charge can affect objects."
    ]
  },
  "1OtP0ISN53cNvKlAFCp4TVdfg1ku0rDcnWO1Fjtt5lVo": {
    "focus": "This lesson develops an understanding of charge by connecting electron transfer with the effects seen in static-electricity demonstrations.",
    "aims": [
      "Use a simple model of an atom to identify protons and electrons.",
      "Explain how electron transfer can produce a net charge and describe evidence from the demonstrations."
    ]
  },
  "1cTz-ISTcKnTeBE3mwluRzpi7vLEO_LYUReNyUoWZLC0": {
    "focus": "This lesson connects the cell with energy supplied to a circuit and explores how switches control a lamp in a one-loop circuit.",
    "aims": [
      "Build and draw a complete one-loop circuit using a cell, lamp and switches.",
      "Use the ramp model and circuit tests to explain how a switch affects the lamp."
    ]
  },
  "1L_OnNeII_d05lZYZ7cUznfej5yfYaQ3yYGlmkl_mmbI": {
    "focus": "This lesson connects the cell with energy supplied to a circuit and explores how switches control a lamp in a one-loop circuit.",
    "aims": [
      "Build and draw a complete one-loop circuit using a cell, lamp and switches.",
      "Use the ramp model and circuit tests to explain how a switch affects the lamp."
    ]
  },
  "1dH_JLVGFfworU1IlSx3Dul5TMSEOddheIZ_LLzUcf9s": {
    "focus": "This lesson investigates whether current changes at different points in a series circuit.",
    "aims": [
      "Place an ammeter in series and record current with the correct units.",
      "Compare readings from different positions and use the evidence to explain the pattern."
    ]
  },
  "1Es1bZb9LRCxcKM10jqAupm2NIFU6uCEhntrQNQsCoyk": {
    "focus": "This lesson investigates whether current changes at different points in a series circuit.",
    "aims": [
      "Place an ammeter in series and record current with the correct units.",
      "Compare readings from different positions and use the evidence to explain the pattern."
    ]
  },
  "10egxwrs0rZA-jT-yaPCvXMKN7iYwUbP041BRnJSXtG0": {
    "focus": "This lesson investigates how changing voltage affects current through a fixed resistor.",
    "aims": [
      "Measure voltage and current safely and record readings with units.",
      "Graph the results and use the relationship between voltage and current to support a conclusion."
    ]
  },
  "1KscIfsLAgqCg0k7EXS7349Dijb8GOt5kecL9gA_2NBg": {
    "focus": "This lesson investigates how changing voltage affects current through a fixed resistor.",
    "aims": [
      "Measure voltage and current safely and record readings with units.",
      "Graph the results and use the relationship between voltage and current to support a conclusion."
    ]
  },
  "14QWdZ3gEtLUR1-cWvOwVFyN4Edytdf13zv63IP68rlc": {
    "focus": "This lesson uses the previous voltage-current investigation to examine how resistance affects current.",
    "aims": [
      "Complete and interpret the graph from the previous investigation.",
      "Change resistance in a circuit, record the current and use the evidence to explain the effect."
    ]
  },
  "1s5L0BpGN3ixh6tqWsNwZ3ycd2WDCpq2sfJnjQYvruOg": {
    "focus": "This lesson uses circuit measurements and a switched-outlet model to investigate reliable connections and how a switch controls a lamp.",
    "aims": [
      "Use circuit evidence to identify faults and explain why a reliable connection matters.",
      "Build and inspect a low-voltage switched-outlet model safely."
    ]
  },
  "1GO8Nzi8Z6xDUnJdoDo8Wuwe-kq1RqO5ZX-zevVaXfOU": {
    "focus": "This lesson applies circuit knowledge to reliable connections and a familiar switched outlet.",
    "aims": [
      "Build and inspect a low-voltage switched-outlet model safely.",
      "Trace the circuit path and explain how the switch controls the lamp."
    ]
  },
  "10s--wmOdxp1fR734etG7b2JnUsNiZzKNY9IpXjgElrk": {
    "focus": "This lesson investigates how two lamps can operate independently in parallel and considers the role of electrical protection.",
    "aims": [
      "Build and test a parallel circuit in which each switch controls its own lamp.",
      "Use a circuit diagram and test results to explain the branches and the role of protective devices."
    ]
  },
  "1TlRge3vHrb2nAxlmYoItLTyYuOJHQyqPJMQLUgPBcEo": {
    "focus": "This lesson explores how moving water and wind can drive generators and how energy is transferred to produce electricity.",
    "aims": [
      "Describe how a turbine and generator can produce electricity.",
      "Compare evidence from the generation stations and relate the examples to New Zealand."
    ]
  },
  "1kXopxcXPgyhZVJpDw6qu050TCjBYyXqDwAon0685Oy8": {
    "focus": "This lesson develops parallel-circuit understanding and connects moving systems with electricity generation.",
    "aims": [
      "Build and test a two-lamp circuit with independently controlled branches.",
      "Describe how movement at a generation station can produce an electrical output and record observations."
    ]
  },
  "1aJ7gjkCTp_JhudjSdMd16kv7pY5bsaTE29qeVC5n4R4": {
    "focus": "This lesson asks students to design, build and test turbine blades for moving air or water.",
    "aims": [
      "Sketch and construct a turbine design using the available materials.",
      "Test the design and explain how a change to the blades affects its movement."
    ]
  },
  "1UyzSUGAF2ZOJi4Be1D8SV9kvos2_oLNIx1yOFzfkLxY": {
    "focus": "This lesson asks students to design, build and test turbine blades for moving air or water.",
    "aims": [
      "Sketch and construct a turbine design using the available materials.",
      "Test the design and explain how a change to the blades affects its movement."
    ]
  },
  "1mVa0uRKtkSZ_dUANQmaQGwCIvlRomaQXnuN5swjAqpE": {
    "focus": "This lesson applies ideas about resistance and energy transfer to electrical hazards and safety measures.",
    "aims": [
      "Identify common electrical hazards and explain how a short circuit can cause heating.",
      "Describe how fuses and circuit breakers help reduce risk and identify safe actions around electrical equipment."
    ]
  },
  "1d37Sx_n_qNVfIb1KqOM3oCQ7N9ypsN1AEHsZJz52r6s": {
    "focus": "This lesson uses the local beach to investigate how wind and moving water can be used to generate electricity.",
    "aims": [
      "Build and test a turbine using the available wind or water source.",
      "Compare the results and explain one design choice using evidence from the investigation."
    ]
  },
  "19QlznYT3rqKHTchwaY0LIGhFJ-uter_dzYVHwmkZBAU": {
    "focus": "This lesson uses the local beach to investigate how wind and moving water can be used to generate electricity.",
    "aims": [
      "Build and test a turbine using the available wind or water source.",
      "Compare the results and explain one design choice using evidence from the investigation."
    ]
  },
  "1mlnEweXYo0_3sWmluA01U3haV_ZGnH3KEG-mfyYvstA": {
    "focus": "Students investigate how boat shape and materials affect whether a model boat floats and how much it can carry.",
    "aims": [
      "Predict whether playdough and foil boats will float.",
      "Build and test a model boat, record what happens and explain how a design change affected the result."
    ]
  },
  "14DcRG7jHVi38lvp4MOoRC8jPmPYPuqyPzvTDOO33XIU": {
    "focus": "This lesson focuses on how parallel branches allow two lamps to operate independently.",
    "aims": [
      "Build and test a two-lamp parallel circuit with a separate switch in each branch.",
      "Use the results to explain what happens to the other lamp when one switch is opened or closed."
    ]
  }
}

DUPLICATE_REFLECTION_IDS = {
    "1OtP0ISN53cNvKlAFCp4TVdfg1ku0rDcnWO1Fjtt5lVo",
    "1dH_JLVGFfworU1IlSx3Dul5TMSEOddheIZ_LLzUcf9s",
    "1Es1bZb9LRCxcKM10jqAupm2NIFU6uCEhntrQNQsCoyk",
    "10egxwrs0rZA-jT-yaPCvXMKN7iYwUbP041BRnJSXtG0",
    "1KscIfsLAgqCg0k7EXS7349Dijb8GOt5kecL9gA_2NBg",
    "14QWdZ3gEtLUR1-cWvOwVFyN4Edytdf13zv63IP68rlc",
    "1s5L0BpGN3ixh6tqWsNwZ3ycd2WDCpq2sfJnjQYvruOg",
    "1GO8Nzi8Z6xDUnJdoDo8Wuwe-kq1RqO5ZX-zevVaXfOU",
    "10s--wmOdxp1fR734etG7b2JnUsNiZzKNY9IpXjgElrk",
    "1aJ7gjkCTp_JhudjSdMd16kv7pY5bsaTE29qeVC5n4R4",
    "1cTz-ISTcKnTeBE3mwluRzpi7vLEO_LYUReNyUoWZLC0",
    "1L_OnNeII_d05lZYZ7cUznfej5yfYaQ3yYGlmkl_mmbI",
    "14DcRG7jHVi38lvp4MOoRC8jPmPYPuqyPzvTDOO33XIU",
}

DROP_FUTURE_TAB_IDS = {
    "14DcRG7jHVi38lvp4MOoRC8jPmPYPuqyPzvTDOO33XIU",
}

WIDE_DOCUMENT_TITLES = (
    "standing waves on a string",
    "sound interference and wavelength",
    "design and build model boats",
)


def _plain(markup):
    value = re.sub(r"<(?:script|style)\b[^>]*>[\s\S]*?</(?:script|style)>", " ", markup, flags=re.I)
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def is_wide_document(title, caption=""):
    value = (str(title or "") + " " + str(caption or "")).casefold()
    return (
        bool(re.search(r"\b(?:lesson|demonstration|activity)\s+plan\b|\bsession record\b", value))
        or (bool(re.match(r"\s*lesson\s+0?\d+", value)) and "worksheet" not in value)
        or any(name in value for name in WIDE_DOCUMENT_TITLES)
    )


def _remove_empty_tables(markup):
    def keep_or_remove(match):
        body = match.group(1)
        cells = re.findall(r"<t[dh]\b[^>]*>([\s\S]*?)</t[dh]>", body, flags=re.I)
        if cells and not any(_plain(cell) for cell in cells) and not re.search(r"<(?:img|svg|iframe)\b", body, flags=re.I):
            return ""
        return match.group(0)
    return re.sub(r"<table\b[^>]*>([\s\S]*?)</table>", keep_or_remove, markup, flags=re.I)


def _remove_empty_headings(markup):
    headings = list(re.finditer(r"<h([2-6])\b[^>]*>([\s\S]*?)</h\1>", markup, flags=re.I))
    for index in range(len(headings) - 1, -1, -1):
        current = headings[index]
        level = int(current.group(1))
        end = next(
            (heading.start() for heading in headings[index + 1:]
             if int(heading.group(1)) <= level),
            len(markup),
        )
        body = markup[current.end():end]
        if not _plain(body) and not re.search(r"<(?:img|svg|iframe)\b", body, flags=re.I):
            markup = markup[:current.start()] + markup[end:]
    return markup


def _section_bounds(markup, name):
    headings = list(re.finditer(r"<h([3-6])\b[^>]*>([\s\S]*?)</h\1>", markup, flags=re.I))
    for index, heading in enumerate(headings):
        if _plain(heading.group(2)).casefold() != name.casefold():
            continue
        level = int(heading.group(1))
        end = next(
            (item.start() for item in headings[index + 1:]
             if int(item.group(1)) <= level),
            len(markup),
        )
        return heading, end
    return None, None


def _section_has_content(markup, name):
    heading, end = _section_bounds(markup, name)
    return bool(heading and _plain(markup[heading.end():end]))


def _insert_field(markup, name, content):
    heading, end = _section_bounds(markup, name)
    if heading:
        if _section_has_content(markup, name):
            return markup
        markup = markup[:heading.start()] + markup[end:]
    targets = list(re.finditer(
        r"<h[3-6]\b[^>]*>\s*(?:Teaching/Pedagogical Approaches|Detailed lesson plan|Teaching and learning sequence|Teaching sequence|Lesson sequence|Learning intention|Success criteria|Resources)\s*</h[3-6]>",
        markup, flags=re.I,
    ))
    position = targets[0].start() if targets else len(markup)
    other = "Learning Aims" if name == "Learning Focus" else "Learning Focus"
    other_heading, other_end = _section_bounds(markup, other)
    if other_heading:
        if name == "Learning Focus":
            position = min(position, other_heading.start())
        else:
            position = other_end
    return markup[:position] + content + markup[position:]


def _drop_duplicate_reflection(markup):
    headings = list(re.finditer(r"<h([3-6])\b[^>]*>([\s\S]*?)</h\1>", markup, flags=re.I))
    post = next(
        (heading for heading in headings
         if re.search(r"post[- ]lesson reflection", _plain(heading.group(2)), flags=re.I)),
        None,
    )
    if not post:
        return markup
    post_end = next((item.start() for item in headings if item.start() > post.start()), len(markup))
    post_text = _plain(markup[post.end():post_end]).casefold()
    for heading in headings:
        if heading.start() <= post.start() or _plain(heading.group(2)).casefold() != "reflection and evaluation":
            continue
        end = next((item.start() for item in headings if item.start() > heading.start()), len(markup))
        duplicate_text = _plain(markup[heading.end():end]).casefold()
        if not duplicate_text:
            continue
        similarity = difflib.SequenceMatcher(None, post_text, duplicate_text).ratio()
        if duplicate_text in post_text or post_text in duplicate_text or similarity >= 0.78:
            return markup[:heading.start()] + markup[end:]
    return markup

def prepare_lesson_markup(document_id, markup):
    """Clean rendered lesson-plan HTML without changing the source Google Doc."""
    markup = _remove_empty_tables(markup)
    if document_id in DROP_FUTURE_TAB_IDS:
        start = re.search(r"<h[3-6]\b[^>]*>\s*Tab 1\s*</h[3-6]>", markup, flags=re.I)
        end = re.search(r"<h[3-6]\b[^>]*>\s*Post[- ]lesson reflection\s*</h[3-6]>", markup, flags=re.I)
        if start and end and end.start() > start.start():
            markup = markup[:start.start()] + markup[end.start():]
    markup = re.sub(
        r"<h([3-6])\b[^>]*>\s*(?:General Information|Tab 1)\s*</h\1>",
        "", markup, flags=re.I,
    )
    markup = re.sub(
        r"<h([3-6])\b[^>]*>\s*Full lesson plan\s*</h\1>",
        "", markup, flags=re.I,
    )
    markup = re.sub(
        r"<h3\b[^>]*>\s*Lesson plan\s*</h3>",
        "<h3>Lesson overview</h3>", markup, flags=re.I,
    )
    markup = re.sub(
        r"<h3\b[^>]*>([\s\S]*?)</h3>",
        lambda match: "" if re.match(r"Lesson\s*0?\d{1,2}\s*[:.\-–]", _plain(match.group(1)), flags=re.I) else match.group(0),
        markup, flags=re.I,
    )
    markup = re.sub(
        r"Students asked many questions during the paper",
        "Students asked many questions during the pepeha",
        markup, flags=re.I,
    )
    for note in (
        "This class-specific account was consolidated from the learning-event record on 4 November 2026. It does not establish that every optional activity in the prepared sequence was completed.",
        "Corrected to Lesson 3 following Haaris's confirmation of the reconstructed Science 2 sequence.",
        "That proposed refinement should not be treated as evidence that hats were used in this first delivery.",
    ):
        markup = markup.replace(note, "")
    markup = re.sub(r"\bmy mentor teacher's informal feedback\b", "My mentor teacher's informal feedback", markup, flags=re.I)
    markup = re.sub(r"<h([3-6])\b([^>]*)>\s*Post lesson evaluation\s*</h\1>",
                    r"<h\1\2>Post-lesson reflection</h\1>", markup, flags=re.I)
    markup = re.sub(r"<h([3-6])\b([^>]*)>\s*Post lesson reflection\s*</h\1>",
                    r"<h\1\2>Post-lesson reflection</h\1>", markup, flags=re.I)
    fields = LESSON_FIELDS.get(document_id)
    if fields:
        missing = []
        if not _section_has_content(markup, "Learning Focus"):
            missing.append(("Learning Focus", f'<h3>Learning Focus</h3><p>{fields["focus"]}</p>'))
        if not _section_has_content(markup, "Learning Aims"):
            aims = "".join(f"<li>{aim}</li>" for aim in fields["aims"])
            missing.append(("Learning Aims", f"<h3>Learning Aims</h3><ul>{aims}</ul>"))
        for name, content in missing:
            markup = _insert_field(markup, name, content)
    markup = _remove_empty_tables(markup)
    if document_id in DUPLICATE_REFLECTION_IDS:
        markup = _drop_duplicate_reflection(markup)
    return _remove_empty_headings(markup)


def finish_portfolio_page(path, markup):
    """Apply approved text corrections to generated register pages."""
    markup = markup.replace(
        "Students asked many questions during the paper",
        "Students asked many questions during the pepeha",
    )
    if path == "learning-events.html":
        markup = re.sub(
            r'<a\b[^>]*href="[^"]*1MjKCuAMEZMyR3x-FFanlguVEQIhMlDaltSbboD4CycM(?:\.html)?[^"]*"[^>]*>Lesson 02 - Y10 Science 1</a>',
            "Lesson 02 plan (not delivered)", markup, flags=re.I,
        )
    return markup
