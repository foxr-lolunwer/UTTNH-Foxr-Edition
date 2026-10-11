# import os
# import json5
# from pathlib import Path
#
#
# class HOI4ModuleExporter:
#     def __init__(self, data):
#         self.data = data
#         self.output_lines = []
#
#     def calculate_value(self, val_obj, mount, index, context_vals):
#         """解析数值对象，处理动态公式、自我引用与自定义小数保留"""
#         if isinstance(val_obj, (int, float)):
#             return round(val_obj, 3) if isinstance(val_obj, float) else val_obj
#
#         base = val_obj.get("base", 0)
#         if isinstance(base, list):
#             base = base[index]
#             if base == 0:
#                 return 0
#         # 处理自我引用
#         if isinstance(base, str):
#             if base in context_vals:
#                 base = context_vals.get(base, 0)
#             else:
#                 print(f"⚠️ 警告: 自我引用解析失败，未在 add_stats 中找到属性 '{base}'，已默认设为 1。")
#                 base = 1
#
#         mnt_val = mount if mount is not None else 1
#         lvl_val = index if index is not None else 1
#
#         add_factor = val_obj.get("add_factor", 0.0)
#         mount_factor = val_obj.get("mount_factor", 0.0)
#         factor = val_obj.get("factor", 1.0)
#
#         # 计算公式：
#         # add_factor 仅随 level 提升生效 (level - 1)
#         # mount_factor 仅随 mount 提升生效 (mount - 1)
#         # 以基准值做底，叠加等级和炮塔数量的影响，最后乘全局系数
#         calc_val = base * (1 + add_factor * (lvl_val - 1)) * (1 + mount_factor * (mnt_val - 1)) * factor
#
#         round_digits = val_obj.get("round", 3)
#         if round_digits <= 0:
#             return int(round(calc_val, 0))
#         return round(calc_val, round_digits)
#
#     def dict_to_pdx(self, data_dict, indent=1):
#         """将 Python 字典递归转换为 Paradox 脚本格式"""
#         lines = []
#         tab = "\t" * indent
#         for key, value in data_dict.items():
#             if isinstance(value, dict):
#                 lines.append(f"{tab}{key} = {{")
#                 lines.append(self.dict_to_pdx(value, indent + 1))
#                 lines.append(f"{tab}}}")
#             elif isinstance(value, list):
#                 if all(isinstance(x, str) for x in value):
#                     lines.append(f"{tab}{key} = {{ " + " ".join(value) + " }")
#                 else:
#                     for item in value:
#                         lines.append(f"{tab}{key} = {item}")
#             else:
#                 v_str = "yes" if isinstance(value, bool) and value else (
#                     "no" if isinstance(value, bool) else str(value))
#                 lines.append(f"{tab}{key} = {v_str}")
#         return "\n".join(lines)
#
#     def generate(self):
#         self.output_lines.append("equipment_modules = {")
#
#         for module_base_id, config in self.data.items():
#             # 仅打印一次注释
#             raw_module_category = config.get("module_category", module_base_id)
#             self.output_lines.append(f"\t# {raw_module_category}")
#
#             # 获取 mount 列表
#             mounts = config.get("mount", [None])
#             if not isinstance(mounts, list):
#                 mounts = [mounts]
#
#             # 解析 level 属性 (支持 int、字符串列表/数组)
#             level_cfg = config.get("level", 1)
#             levels: list
#             if isinstance(level_cfg, int) and level_cfg > 1:
#                 levels = list(range(1, level_cfg + 1))
#             elif isinstance(level_cfg, list):
#                 levels = level_cfg
#             else:
#                 levels = [None]
#
#             # 双重循环处理 level 和 mount 的组合
#             for idx, lvl in enumerate(levels):
#                 for mnt in mounts:
#                     # 动态构建 module_id
#                     module_id = module_base_id
#                     format_id = config.get("id", "")
#                     if format_id:
#                         format_id: str = format_id.format(
#                                 base=module_base_id,
#                                 level=lvl if lvl is not None else "",
#                                 mount=mnt if mnt is not None else ""
#                             )
#                         module_id = format_id
#                     else:
#                         if mnt is not None:
#                             module_id += f"_m{mnt}"
#                         if lvl is not None:
#                             module_id += f"_l{lvl}"
#
#                     pdx_module = {}
#                     context_vals = {}
#                     # parent: 不写或为 True 时有 level 自动生成；为 False 时不写；为 str 时原样保留
#                     parent_cfg = config.get("parent", True)
#                     if parent_cfg is not False and parent_cfg != "false":
#                         if isinstance(parent_cfg, str):
#                             pdx_module["parent"] = parent_cfg
#                         elif lvl is not None:
#                             # 确定上一级的 level 标识
#                             if isinstance(lvl, int) and lvl > 1:
#                                 prev_lvl = lvl - 1
#                                 pdx_module["parent"] = module_id.replace(f"_l{lvl}", f"_l{prev_lvl}")
#                             elif isinstance(lvl, str) and idx > 0:
#                                 # 若 level 是字符串数组且当前不是第 0 个，自动将 parent 指向数组上一项
#                                 prev_lvl = levels[idx - 1]
#                                 pdx_module["parent"] = module_id.replace(f"_l{lvl}", f"_l{prev_lvl}")
#
#                     if "gui_category" in config:
#                         raw_category = config.get("gui_category", None)
#                         value = raw_category.format(
#                             level=lvl if lvl is not None else "",
#                             mount=mnt if mnt is not None else ""
#                         )
#                         pdx_module["gui_category"] = value
#                     if "module_category" in config:
#                         raw_category = config.get("module_category", None)
#                         value = raw_category.format(
#                             level=lvl if lvl is not None else "",
#                             mount=mnt if mnt is not None else ""
#                         )
#                     else:
#                         value = module_base_id
#                         print(f"⚠️ 警告: {module_base_id} 没有定义module_category")
#                     module_category = value
#                     pdx_module["module_category"] = value
#
#                     for meta_key in ["abbreviation", "gfx", "sfx"]:
#                         if meta_key not in config:
#                             continue
#                         value = config[meta_key]
#                         pdx_module[meta_key] = value
#
#                     # 属性修饰区块计算
#                     for stat_block in ["add_stats", "multiply_stats", "add_average_stats"]:
#                         if stat_block in config:
#                             pdx_module[stat_block] = {}
#                             for stat_key, stat_val in config[stat_block].items():
#                                 val = self.calculate_value(stat_val, mnt, idx, context_vals)
#                                 if val == 0:
#                                     continue
#                                 context_vals[stat_key] = val
#                                 pdx_module[stat_block][stat_key] = val
#
#                     # 改装逻辑
#                     if "can_convert_from" in config:
#                         conv_cfg_val = config["can_convert_from"]
#                         conv_block = {}
#                         if isinstance(conv_cfg_val, list):
#                             conv_cfg = conv_cfg_val[idx]
#                         else:
#                             conv_cfg = conv_cfg_val
#
#                         if "module" in conv_cfg:
#                             conv_block["module"] = module_id if conv_cfg["module"] else conv_cfg["module"]
#
#                         if "module_category" in conv_cfg:
#                             match conv_cfg["module_category"]:
#                                 case "this": conv_block["module_category"] = module_category
#                                 case _: conv_block["module_category"] = conv_cfg["module_category"]
#
#                         if "convert_cost_ic" in conv_cfg:
#                             use_mount_scale = conv_cfg["convert_cost_ic"].get("mount", True)
#                             mock_mount = mnt if use_mount_scale else 1
#                             conv_block["convert_cost_ic"] = self.calculate_value(
#                                 conv_cfg["convert_cost_ic"], mock_mount, idx, context_vals
#                             )
#                         pdx_module["can_convert_from"] = conv_block
#
#                     # 独立成本与消耗计算
#                     for cost_key in ["dismantle_cost_ic", "manpower"]:
#                         if cost_key in config:
#                             val = self.calculate_value(config[cost_key], mnt, idx, context_vals)
#                             if val == 0:
#                                 continue
#                             elif isinstance(val, list):
#                                 pdx_module[cost_key] = val[idx]
#                             pdx_module[cost_key] = val
#
#                     for meta_key in ["build_cost_resources", "critical_parts", "forbid_module_categories", "allowed_module_categories"]:
#                         if meta_key in config:
#                             pdx_module[meta_key] = config[meta_key]
#
#                     # 组装并追加输出
#                     self.output_lines.append(f"\t{module_id} = {{")
#                     self.output_lines.append(self.dict_to_pdx(pdx_module, indent=2))
#                     self.output_lines.append("\t}")
#
#         self.output_lines.append("}")
#         return "\n".join(self.output_lines)
#
#
# def batch_export_modules(json5_file_paths, output_folder):
#     """批量读取 JSON5 并导出同名 txt 到目标文件夹"""
#     os.makedirs(output_folder, exist_ok=True)
#
#     for file_path in json5_file_paths:
#         try:
#             with open(file_path, "r", encoding="utf-8") as f:
#                 data = json5.load(f)
#
#             exporter = HOI4ModuleExporter(data)
#             pdx_content = exporter.generate()
#
#             base_name = Path(file_path).stem
#             output_path = os.path.join(output_folder, f"{base_name}.txt")
#
#             with open(output_path, "w", encoding="utf-8") as f:
#                 f.write(pdx_content)
#
#             print(f"✅ 成功导出: {output_path}")
#
#         except Exception as e:
#             print(f"❌ 导出失败 {file_path}: {str(e)}")
#
#
# # 你可以通过调用 batch_export_modules(['路径1.json5', ...], '输出目录') 来执行处理
# # ==========================================
# # 运行配置区
# # ==========================================
# if __name__ == "__main__":
#     # 定义输入的 JSON5 文件列表
#     INPUT_JSON5_FILES = [
#         # "guns.json5",
#         "fixed_slot.json5",
#         # "data/ca_guns.json5",
#         # "data/dd_torpedoes.json5"
#     ]
#
#     # 定义输出的目标文件夹
#     OUTPUT_FOLDER = "out"
#
#     # 执行批量导出
#     batch_export_modules(INPUT_JSON5_FILES, OUTPUT_FOLDER)

import os
import json5
from pathlib import Path


class HOI4ModuleExporter:
    def __init__(self, data):
        self.data = data
        self.output_lines = []

    def resolve_prop(self, val, idx, is_list_prop=False):
        """
        处理属性的多态表现。支持将任意属性写为数组（按 level 索引）。
        :param val: 原始数据值
        :param idx: 当前的 level 索引
        :param is_list_prop: 标记该属性本身是否在 PDX 语法中就是个列表（如 critical_parts）
        """
        if val is None:
            return None

        if isinstance(val, list):
            if not val:
                return val if is_list_prop else None

            if is_list_prop:
                # 嵌套数组/字典代表按 level 拆分的矩阵；一维纯字符串数组代表通用列表
                if isinstance(val[0], (list, dict)):
                    return val[idx] if idx < len(val) else None
                return val
            else:
                return val[idx] if idx < len(val) else None

        return val

    def calculate_value(self, val_obj, mount, index, context_vals):
        """解析数值对象，处理动态公式、自我引用与自定义小数保留"""
        # 1. 新增：如果传入的是纯数组/列表，直接按当前 index 提取对应数值
        if isinstance(val_obj, list):
            if not val_obj:
                return 0
            val_obj = val_obj[index] if index < len(val_obj) else val_obj[-1]

        # 2. 如果提取后是基础数值（int 或 float），直接返回
        if isinstance(val_obj, (int, float)):
            return round(val_obj, 3) if isinstance(val_obj, float) else val_obj
        if not val_obj:
            return 0

        # 3. 字典结构的复杂计算逻辑
        base = val_obj.get("base", 0)
        if isinstance(base, list):
            base = base[index] if index < len(base) else 0
            if base == 0:
                return 0

        if isinstance(base, str):
            lvl_str = index if index is not None else ""
            mnt_str = mount if mount is not None else ""
            base = base.format(level=lvl_str, mount=mnt_str)

            if base.startswith("[") and base.endswith("]"):
                base = base[1:-1]
            if base == "this":
                base = "build_cost_ic"

            if base in context_vals:
                base = context_vals.get(base, 0)
            else:
                print(f"⚠️ 警告: 自我引用解析失败，未在 context_vals 中找到属性 '{base}'，已默认设为 1。")
                base = 1

        mnt_val = mount if mount is not None else 1
        lvl_val = index + 1 if index is not None else 1

        add_factor = val_obj.get("add_factor", 0.0)
        mount_factor = val_obj.get("mount_factor", 0.0)
        factor = val_obj.get("factor", 1.0)

        calc_val = base * (1 + add_factor * (lvl_val - 1)) * (1 + mount_factor * (mnt_val - 1)) * factor

        round_digits = val_obj.get("round", 3)
        if round_digits <= 0:
            return int(round(calc_val, 0))
        return round(calc_val, round_digits)

    def dict_to_pdx(self, data_dict, indent=1):
        """将 Python 字典递归转换为 Paradox 脚本格式"""
        lines = []
        tab = "\t" * indent
        for key, value in data_dict.items():
            if isinstance(value, dict):
                lines.append(f"{tab}{key} = {{")
                lines.append(self.dict_to_pdx(value, indent + 1))
                lines.append(f"{tab}}}")
            elif isinstance(value, list):
                if all(isinstance(x, str) for x in value):
                    lines.append(f"{tab}{key} = {{ " + " ".join(value) + " }")
                else:
                    for item in value:
                        lines.append(f"{tab}{key} = {item}")
            else:
                v_str = "yes" if isinstance(value, bool) and value else (
                    "no" if isinstance(value, bool) else str(value))
                lines.append(f"{tab}{key} = {v_str}")
        return "\n".join(lines)

    def generate(self):
        self.output_lines.append("equipment_modules = {")

        for module_base_id, config in self.data.items():
            raw_module_category = config.get("module_category", module_base_id)
            if isinstance(raw_module_category, list):
                raw_module_category = raw_module_category[0]
            self.output_lines.append(f"\t# {raw_module_category}")

            mounts = config.get("mount", [None])
            if not isinstance(mounts, list):
                mounts = [mounts]

            level_cfg = config.get("level", 1)
            if isinstance(level_cfg, int) and level_cfg > 1:
                levels = list(range(1, level_cfg + 1))
            elif isinstance(level_cfg, list):
                levels = level_cfg
            else:
                levels = [None]

            for idx, lvl in enumerate(levels):
                for mnt in mounts:
                    pdx_module = {}
                    context_vals = {}

                    lvl_str = lvl if lvl is not None else ""
                    mnt_str = mnt if mnt is not None else ""

                    # 1. 动态构建 module_id
                    format_id = self.resolve_prop(config.get("id"), idx)
                    if format_id:
                        module_id = format_id.format(base=module_base_id, level=lvl_str, mount=mnt_str)
                    else:
                        module_id = module_base_id
                        if mnt is not None:
                            module_id += f"_m{mnt}"
                        if lvl is not None:
                            module_id += f"_l{lvl}"

                    # 2. Parent 逻辑 (紧跟在 module_id 之后)
                    parent_cfg = self.resolve_prop(config.get("parent", True), idx)
                    if parent_cfg is not False and str(parent_cfg).lower() != "false":
                        if isinstance(parent_cfg, str):
                            pdx_module["parent"] = parent_cfg.format(level=lvl_str, mount=mnt_str)
                        elif lvl is not None:
                            if isinstance(lvl, int) and lvl > 1:
                                prev_lvl = lvl - 1
                                pdx_module["parent"] = module_id.replace(f"_l{lvl}", f"_l{prev_lvl}")
                            elif isinstance(lvl, str) and idx > 0:
                                prev_lvl = levels[idx - 1]
                                pdx_module["parent"] = module_id.replace(f"_l{lvl}", f"_l{prev_lvl}")

                    # 3. gui_category & module_category
                    gui_cat = self.resolve_prop(config.get("gui_category"), idx)
                    if gui_cat:
                        pdx_module["gui_category"] = gui_cat.format(level=lvl_str, mount=mnt_str)

                    mod_cat = self.resolve_prop(config.get("module_category"), idx)
                    if mod_cat:
                        module_category = mod_cat.format(level=lvl_str, mount=mnt_str)
                    else:
                        module_category = module_base_id
                        print(f"⚠️ 警告: {module_base_id} 没有定义 module_category")
                    pdx_module["category"] = module_category # module_category->category

                    # 4. 元数据 (abbreviation, gfx, sfx)
                    for meta_key in ["abbreviation", "gfx", "sfx"]:
                        val = self.resolve_prop(config.get(meta_key), idx)
                        if val is not None:
                            pdx_module[meta_key] = val

                    # 5. 属性修饰区块计算
                    for stat_block in ["add_stats", "multiply_stats", "add_average_stats"]:
                        block_val = self.resolve_prop(config.get(stat_block), idx)
                        if block_val:
                            pdx_module[stat_block] = {}
                            for stat_key, stat_val in block_val.items():
                                val = self.calculate_value(stat_val, mnt, idx, context_vals)
                                if val != 0:
                                    context_vals[stat_key] = val
                                    pdx_module[stat_block][stat_key] = val

                    # 6. 改装逻辑 (can_convert_from)
                    conv_cfg = self.resolve_prop(config.get("can_convert_from"), idx)
                    if conv_cfg and isinstance(conv_cfg, dict):
                        conv_block = {}

                        if "module" in conv_cfg:
                            m_val = conv_cfg["module"]
                            if isinstance(m_val, str):
                                conv_block["module"] = m_val.format(level=lvl_str, mount=mnt_str)
                            elif isinstance(m_val, bool):
                                conv_block["module"] = module_id if m_val else ""
                            else:
                                conv_block["module"] = m_val

                        if "module_category" in conv_cfg:
                            cat_val = conv_cfg["module_category"]
                            if cat_val == "this":
                                conv_block["module_category"] = module_category
                            else:
                                conv_block["module_category"] = cat_val.format(level=lvl_str, mount=mnt_str)

                        if "convert_cost_ic" in conv_cfg:
                            c_cost_cfg = conv_cfg["convert_cost_ic"]
                            use_mount_scale = c_cost_cfg.get("mount", True) if isinstance(c_cost_cfg, dict) else True
                            mock_mount = mnt if use_mount_scale else 1
                            conv_block["convert_cost_ic"] = self.calculate_value(
                                c_cost_cfg, mock_mount, idx, context_vals
                            )

                        if conv_block:
                            pdx_module["can_convert_from"] = conv_block

                    # 7. 独立成本与消耗计算
                    for cost_key in ["build_cost_ic", "dismantle_cost_ic", "manpower"]:
                        cost_val = self.resolve_prop(config.get(cost_key), idx)
                        if cost_val is not None:
                            val = self.calculate_value(cost_val, mnt, idx, context_vals)
                            if val != 0:
                                context_vals[cost_key] = val
                                pdx_module[cost_key] = val

                    # 8. 资源与限制列表
                    for meta_key in ["build_cost_resources", "critical_parts", "forbid_module_categories", "allowed_module_categories"]:
                        val = self.resolve_prop(config.get(meta_key), idx, is_list_prop=True)
                        if val is not None:
                            pdx_module[meta_key] = val

                    # 9. 组装并追加输出
                    self.output_lines.append(f"\t{module_id} = {{")
                    self.output_lines.append(self.dict_to_pdx(pdx_module, indent=2))
                    self.output_lines.append("\t}")

        self.output_lines.append("}")
        return "\n".join(self.output_lines)


def batch_export_modules(json5_file_paths, output_folder):
    """批量读取 JSON5 并导出同名 txt 到目标文件夹"""
    os.makedirs(output_folder, exist_ok=True)

    for file_path in json5_file_paths:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json5.load(f)

        exporter = HOI4ModuleExporter(data)
        pdx_content = exporter.generate()

        base_name = Path(file_path).stem
        output_path = os.path.join(output_folder, f"{base_name}.txt")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(pdx_content)

        print(f"✅ 成功导出: {output_path}")


if __name__ == "__main__":
    INPUT_JSON5_FILES = [
        "guns.json5",
        # "fixed_slot.json5",
    ]
    OUTPUT_FOLDER = "out"
    batch_export_modules(INPUT_JSON5_FILES, OUTPUT_FOLDER)
