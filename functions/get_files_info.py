import os

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        # 🔒 منع الخروج خارج working directory
        if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        # 📁 لازم يكون directory فعلاً مجلد
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        # 📂 قراءة الملفات
        items = os.listdir(target_dir)

        # 🧾 بناء الناتج
        result_lines = []

        header = "Result for current directory:" if directory == "." else f"Result for '{directory}' directory:"
        result_lines.append(header)

        for item in items:
            item_path = os.path.join(target_dir, item)

            try:
                size = os.path.getsize(item_path)
                is_dir = os.path.isdir(item_path)

                result_lines.append(
                    f"  - {item}: file_size={size} bytes, is_dir={is_dir}"
                )

            except Exception as e:
                result_lines.append(f"  - {item}: Error: {str(e)}")

        return "\n".join(result_lines)

    except Exception as e:
        return f"Error: {str(e)}"
