# ACD-E26 Portfolio Template

[Open my portfolio website][portfolio-site]

[portfolio-site]: https://advancedcomputationaldesign-sdu.github.io/acd-e26-portfolio-jordana27/

Use this repository to publish your final portfolio as a GitHub Pages site bringing together four assignments. Each assignment has two pages. **Assignment Brief** displays the course brief, and **Project Documentation** displays your assignment README.

---

## 1. Fill Your Assignments

1. Accept the portfolio assignment in Classroom 50. In GitHub Desktop, clone your individual portfolio repository.
2. For each completed assignment, open its repository on GitHub, select **Code → Download ZIP**, and extract it. Copy only your completed `README.md`, code, settings and model files into the **existing** assignment folder. For example, your A2 report goes directly in `A2/README.md`. Copying an entire repository folder can bury your report one level too deep or overwrite the portfolio settings. Leave the enclosing folder, `.git/`, `.github/` and any site configuration from the old repository behind.
3. Each assignment’s `images/` folder contains one supplied figure for its brief. **Do not delete, rename or overwrite that file.** Add your own figures alongside it with descriptive filenames. For example, link to `baseline.png` in your report with `![Baseline](images/baseline.png)`.

| Assignment folder | Supplied brief image to keep |
| --- | --- |
| `A1/images/` | `a1_brief_image.png` |
| `A2/images/` | `a2_brief_image.png` |
| `A3/images/` | `a3_brief_image.png` |
| `A4/images/` | `a4_brief_image.jpg` |

Keep each supplied `BRIEF.md` and its figures intact. Add your own results to `README.md`. Keep the portfolio’s `index.md` files in place so readers can reach both pages from the assignment menu.

For A3, save your finished `adaptive_panelization.gh` beside `A3/README.md`. In that report’s **Run Instructions**, add `[Download my Grasshopper definition](adaptive_panelization.gh)` so readers can open your model.

You can use your reports as submitted. If you want to explain a design choice in more detail, you could sketch a step in your algorithm, list the settings for two runs in a table, or annotate a figure to show what changed.

In each report, keep your **Development Record**, your sources, and your note on whether and how you used AI. Together, the four records form your individual written reflection.

---

## 2. Update Site Config

Open `_config.yml` and replace `Your Name` in the `title` field with your name. It appears at the top of the sidebar and links to your homepage. This is the only required configuration change. You can also change the color scheme from `light` to `dark`. GitHub Pages sets the site path for your repository. If you customize the theme or navigation, check your changes on the published site.

Replace this guide in the root `README.md` with your own introduction and a short description of what you made in each assignment. You can start with the [Landing Page Template](#landing-page-template). Remove its sample wording and placeholders. Write any additional pages in your own words, and use figures from your work to show your results. You can reopen this guide from the README’s **History** on GitHub after you replace it.

---

## 3. View Your Published Portfolio

Your portfolio is automatically published through GitHub Pages when you accept the assignment in Classroom 50. Every push to `main` automatically updates your published website.

1. Commit your changes in GitHub Desktop and push to `main`.
2. Allow a few minutes for your website to update.
3. Click **Open my portfolio website** at the top of your repository README on GitHub.

### Check Your Published Portfolio

Open your **published site** in a browser and review it as someone who only has that link.

- [ ] Your name appears in the sidebar. The homepage introduces your four projects in your own words. You have removed setup instructions, sample text and placeholders from your homepage and reports.
- [ ] All four assignment menus open. Each **Assignment Brief** shows the supplied text and figures. Each **Project Documentation** page shows your completed report and Development Record.
- [ ] Your figures load, tables and code blocks are readable, and project links and model downloads open. Try the A3 Grasshopper download from the published report.
- [ ] Your code runs and your Grasshopper definitions open with the files you included.

If the site is still missing or shows an older version, check the Pages build under **Actions**. Email the instructor before the deadline with your repository link, the Pages URL you tried and any build error.

---

## 4. Submit to Digital Eksamen

The ZIP you hand in through **Digital Eksamen** is your official submission.

1. Open your portfolio repository on GitHub, select `main`, and confirm that your final commit is visible.
2. Choose **Code → Download ZIP** to download that version with all four assignment folders.
3. Follow any filename instructions in Digital Eksamen. Otherwise, use your SDU username followed by `_ACD26_Portfolio.zip`. For example, `abc123@student.sdu.dk` becomes `abc123_ACD26_Portfolio.zip`.
4. Upload the ZIP to the E26 portfolio hand-in in Digital Eksamen, complete the submission and check that it is marked as submitted. If you change your work before the deadline, download the updated ZIP and make sure Digital Eksamen has the final version.

---

## Repository Layout

```text
README.md          # Setup guide and editable portfolio homepage
_config.yml        # Site title and color scheme
index.md           # Displays the root README as the homepage
A1/ ... A4/        # One folder per assignment
  ├── index.md     # Assignment navigation
  ├── BRIEF.md     # Assignment brief
  ├── README.md    # Your project documentation
  ├── images/      # Supplied course figures and your project images
  └── project files
```

---

## Troubleshooting

- **Missing images.** Check the filename, capitalization and relative path. If `A2/README.md` uses `images/baseline.png`, the file belongs in `A2/images/`.
- **Project page still shows the starter.** Check that your report replaced `A2/README.md`, for example. A file inside `A2/assignment-main/` is one folder too deep.
- **Website link still opens the guide.** You can access your published portfolio directly at `https://advancedcomputationaldesign-sdu.github.io/REPOSITORY-NAME/`. Replace `REPOSITORY-NAME` with the exact name of your portfolio repository.

---

## Landing Page Template

Use the example below to draft your homepage. Replace the contents of this root `README.md` with the text inside the code fence, then add your name and adapt the descriptions to your work. Keep the website link and its reference definition so your repository links to your published portfolio. Highlights and contact details are optional.

```md
# Your Name — ACD-E26 Portfolio

[Open my portfolio website][portfolio-site]

[portfolio-site]: #assignments

## Overview

This portfolio documents four computational design studies developed for Advanced Computational Design. Across the series, I investigate [your theme] through [your methods or tools], iterating through prototypes, parameter sweeps and visual evaluation.

## Assignments

### [A1: Parametric RGB Composition and 3D Surfaces](A1/)

In A1, I use NumPy to combine continuous spatial functions into an RGB composition and a matching colored surface. I vary one parameter to explore how it changes both representations.

### [A2: Exploring Fractals through Recursive Geometric Patterns](A2/)

In A2, I build a recursive geometric system to explore branching and fractal-like growth. I compare how two spatial influences change the growth of the same system.

### [A3: Adaptive Surface Panelization](A3/)

In A3, I panelize a heightmap-driven NURBS surface in Grasshopper. I compare how two starting grids develop as my rule adds grid lines where the panels fit poorly.

### [A4: Parametric Structural Canopy](A4/)

In A4, I design a canopy system driven by a heightmap and implemented in Grasshopper with Python 3. I tessellate the roof, generate branching supports and check where they meet the canopy.

## Highlights (optional)

- **Technique:** [A technique you used across assignments]
- **Best result:** [One outcome and where it appears]
- **Next step:** [One extension you would test]

## Contact (optional)

- GitHub: [Your profile]
- Email: [Your email]
```
