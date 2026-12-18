---
layout: default
title: ACD-E26 Portfolio
nav_order: 1
search_exclude: true
nav_exclude: true
---

{% capture homepage %}{% include_relative README.md %}{% endcapture %}
{{ homepage | remove_first: '[Open my portfolio website][portfolio-site]' | markdownify }}
