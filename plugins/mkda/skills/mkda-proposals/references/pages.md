# Pages

`assets/template.html` has the CSS and one example of each page. CSS classes in brackets.

Always:

1. **Cover** (`.photo-bg.cover`): photo, logo, title about the client, who it is for, date. No subtitle listing the services. Without a photo remove `.ph`.
2. **The project** (`.proj`): where the client is and why now. Two short paragraphs, up to three true key numbers (`.stats`). When there is enough true material, one page before it for the client's story: a timeline, the founders, their numbers.
3. **How we work** (`.flow`): the steps, who does what and when the client approves. A sample calendar only for recurring content, with real dates: check the weekday of the 1st.
4. **One page per service** (`.groups`, `.deal`): what is included and what they receive. **No price yet.**
5. **In 10 seconds** (`.plans`, `data-page="summary"`): the services side by side, what they receive, the price.
6. **What you spend** (`.end`, `data-page="prices"`): every figure in one table, one-off and monthly apart, up to three frequent questions, validity, signature.
7. **Closing** (`.cover`, `data-page="closing"`): thanks, a line that picks up the cover, one action to start, contacts.

`check.py` reads `data-page`: no price before page 5, closing last. If the user wants prices on each service page, remove the three attributes and save it as a rule.

Merge what fits on one page. A long proposal gets numbered chapters (the client, the proposal, the services, the cost).
