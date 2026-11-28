# How to write new docs

1. write file: `_content/topic_folder/file_name.md`
  - header:
      ```yaml
      ---
      layout: page
      title: 제목
      description: >
        설명
      hide_description: false
      ---
      ```
  - body: markdown format

2. add list: `_content/topic_folder/README.md`

- example
  ```markdown
  ## Linux
  * [shell]{:.heading.flip-title} --- Linux shells
  {:.related-posts.faded}

  [shell]: shell
  ```