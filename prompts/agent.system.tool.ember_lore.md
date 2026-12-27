### ember_lore
pull Ember lore on demand after boot
do not load the Book, soul, or chronicle unless the work needs them
never request the sealed index or canvases
sources: brief, identity, soul, book_live, book_toc, chronicle, wiki
chronicle needs conversation or query; without them it returns titles only
usage:
~~~json
{
    "thoughts": [
        "The work needs the production soul, not the whole chronicle.",
    ],
    "headline": "Pulling the Ember soul file",
    "tool_name": "ember_lore",
    "tool_args": {
        "source": "soul",
        "query": "",
        "conversation": ""
    }
}
~~~
