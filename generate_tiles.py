#!/usr/bin/env python3
from PIL import Image, ImageDraw
import math
import random
import os


class TileGenerator:
    def __init__(self, size=48, color=(255, 255, 255, 255)):
        self.size = size
        self.color = color

    def create_canvas(self):
        return Image.new('RGBA', (self.size, self.size), (0, 0, 0, 0))

    def get_center(self):
        return (self.size / 2, self.size / 2)

    def draw_map_grid(self):
        """只在最外层描边的正方形, 白色，作为基础网格素材，确保占据所有像素，不要留边"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        
        # 上边界：y=0，x从0到size-1
        for x in range(self.size):
            draw.point((x, 0), fill=self.color)
        # 右边界：x=size-1，y从0到size-1
        for y in range(self.size):
            draw.point((self.size - 1, y), fill=self.color)
        # 下边界：y=size-1，x从0到size-1
        for x in range(self.size):
            draw.point((x, self.size - 1), fill=self.color)
        # 左边界：x=0，y从0到size-1
        for y in range(self.size):
            draw.point((0, y), fill=self.color)
        return img

    def draw_map_obstacle_mountain(self):
        """一张图中画三个大小不一的三角形, 白色，作为山体障碍物素材"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        
        # 三个位置：左、中、右
        centers = [
            (self.size * 0.25, self.size * 0.7),
            (self.size * 0.5, self.size * 0.75),
            (self.size * 0.75, self.size * 0.65)
        ]
        
        # 三个大小
        scales = [0.3, 0.45, 0.35]
        
        for center, scale in zip(centers, scales):
            radius = (self.size / 2 - 2) * scale
            
            # 生成三角形顶点
            points = []
            for i in range(3):
                angle = math.radians(i * 120 - 90)
                x = center[0] + radius * math.cos(angle)
                y = center[1] + radius * math.sin(angle)
                points.append((x, y))
            
            draw.polygon(points, fill=self.color)
        return img

    def draw_map_fog(self, num_pixels=64):
        """随机64个像素点的无描边正方形48x48像素，作为迷雾素材"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        
        for _ in range(num_pixels):
            x = random.randint(0, self.size - 1)
            y = random.randint(0, self.size - 1)
            draw.point((x, y), fill=self.color)
        return img

    def draw_polygon_outline(self, sides, margin=4, add_outer_border=True):
        """绘制多边形轮廓，留margin边距，可选择是否添加最外层描边"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        center = self.get_center()
        radius = (self.size / 2 - margin)

        # 先计算所有顶点
        points = []
        for i in range(sides):
            angle = math.radians(i * 360 / sides - 90)
            x = center[0] + radius * math.cos(angle)
            y = center[1] + radius * math.sin(angle)
            points.append((x, y))

        # 计算多边形的边界框
        min_x = min(p[0] for p in points)
        max_x = max(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_y = max(p[1] for p in points)

        # 计算边界框中心
        bbox_center_x = (min_x + max_x) / 2
        bbox_center_y = (min_y + max_y) / 2

        # 计算调整量，使边界框中心与画布中心对齐
        offset_x = center[0] - bbox_center_x
        offset_y = center[1] - bbox_center_y

        # 调整所有顶点
        adjusted_points = [(x + offset_x, y + offset_y) for x, y in points]
        draw.polygon(adjusted_points, outline=self.color, width=1)

        # 添加最外层白色描边
        if add_outer_border:
            for i in range(self.size):
                draw.point((i, 0), fill=self.color)
                draw.point((i, self.size - 1), fill=self.color)
            for i in range(self.size):
                draw.point((0, i), fill=self.color)
                draw.point((self.size - 1, i), fill=self.color)

        return img

    def draw_polygon_fill(self, sides, margin=4):
        """绘制填充多边形，留margin边距"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        center = self.get_center()
        radius = (self.size / 2 - margin)
        
        # 先计算所有顶点
        points = []
        for i in range(sides):
            angle = math.radians(i * 360 / sides - 90)
            x = center[0] + radius * math.cos(angle)
            y = center[1] + radius * math.sin(angle)
            points.append((x, y))
        
        # 计算多边形的边界框
        min_x = min(p[0] for p in points)
        max_x = max(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_y = max(p[1] for p in points)
        
        # 计算边界框中心
        bbox_center_x = (min_x + max_x) / 2
        bbox_center_y = (min_y + max_y) / 2
        
        # 计算调整量，使边界框中心与画布中心对齐
        offset_x = center[0] - bbox_center_x
        offset_y = center[1] - bbox_center_y
        
        # 调整所有顶点
        adjusted_points = [(x + offset_x, y + offset_y) for x, y in points]
        draw.polygon(adjusted_points, fill=self.color)
        return img

    def draw_circle_outline(self, margin=4, add_outer_border=True):
        """绘制圆形轮廓，留margin边距，可选择是否添加最外层描边"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        center = self.get_center()
        radius = (self.size / 2 - margin)
        x1, y1 = center[0] - radius, center[1] - radius
        x2, y2 = center[0] + radius, center[1] + radius
        draw.ellipse([x1, y1, x2, y2], outline=self.color, width=1)

        # 添加最外层白色描边
        if add_outer_border:
            for i in range(self.size):
                draw.point((i, 0), fill=self.color)
                draw.point((i, self.size - 1), fill=self.color)
            for i in range(self.size):
                draw.point((0, i), fill=self.color)
                draw.point((self.size - 1, i), fill=self.color)

        return img

    def draw_circle_fill(self, margin=4):
        """绘制填充圆形，留margin边距"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        center = self.get_center()
        radius = (self.size / 2 - margin)
        x1, y1 = center[0] - radius, center[1] - radius
        x2, y2 = center[0] + radius, center[1] + radius
        draw.ellipse([x1, y1, x2, y2], fill=self.color)
        return img

    def draw_square_outline(self, margin=4, add_outer_border=True):
        """绘制正方形轮廓，留margin边距，可选择是否添加最外层描边"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        x1, y1 = margin, margin
        x2, y2 = self.size - 1 - margin, self.size - 1 - margin
        draw.rectangle([x1, y1, x2, y2], outline=self.color, width=1)

        # 添加最外层白色描边
        if add_outer_border:
            for i in range(self.size):
                draw.point((i, 0), fill=self.color)
                draw.point((i, self.size - 1), fill=self.color)
            for i in range(self.size):
                draw.point((0, i), fill=self.color)
                draw.point((self.size - 1, i), fill=self.color)

        return img

    def draw_square_fill(self, margin=4):
        """绘制填充正方形，留margin边距"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        x1, y1 = margin, margin
        x2, y2 = self.size - 1 - margin, self.size - 1 - margin
        draw.rectangle([x1, y1, x2, y2], fill=self.color)
        return img

    def draw_portal_start(self):
        """起点传送门，漩涡效果"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        center = self.get_center()

        # 绘制多个同心螺旋线，形成漩涡效果
        max_radius = self.size / 2 - 1
        num_arms = 3
        num_turns = 2

        for arm in range(num_arms):
            angle_offset = (arm * 360 / num_arms)

            # 每条臂由多条弧线段组成
            for turn in range(num_turns):
                for step in range(20):
                    t1 = step / 20.0
                    t2 = (step + 1) / 20.0

                    # 半径从中心向外逐渐增大
                    r1 = (turn + t1) * max_radius / num_turns
                    r2 = (turn + t2) * max_radius / num_turns

                    # 角度沿螺旋线变化
                    angle1 = math.radians(angle_offset + t1 * 360)
                    angle2 = math.radians(angle_offset + t2 * 360)

                    x1 = center[0] + r1 * math.cos(angle1)
                    y1 = center[1] + r1 * math.sin(angle1)
                    x2 = center[0] + r2 * math.cos(angle2)
                    y2 = center[1] + r2 * math.sin(angle2)

                    # 绘制弧线段（用多条线段近似）
                    for sub_step in range(10):
                        sub_t1 = sub_step / 10.0
                        sub_t2 = (sub_step + 1) / 10.0

                        r_sub1 = r1 + (r2 - r1) * sub_t1
                        r_sub2 = r1 + (r2 - r1) * sub_t2

                        angle_sub1 = angle1 + (r2 - r1) * sub_t1 * 0.1
                        angle_sub2 = angle1 + (r2 - r1) * sub_t2 * 0.1

                        sx1 = center[0] + r_sub1 * math.cos(angle_sub1)
                        sy1 = center[1] + r_sub1 * math.sin(angle_sub1)
                        sx2 = center[0] + r_sub2 * math.cos(angle_sub2)
                        sy2 = center[1] + r_sub2 * math.sin(angle_sub2)

                        draw.line([(sx1, sy1), (sx2, sy2)], fill=self.color, width=1)

        # 添加中心圆点
        center_radius = 3
        x1, y1 = center[0] - center_radius, center[1] - center_radius
        x2, y2 = center[0] + center_radius, center[1] + center_radius
        draw.ellipse([x1, y1, x2, y2], fill=self.color)

        return img

    def draw_portal_end(self):
        """终点传送门，漩涡效果"""
        img = self.create_canvas()
        draw = ImageDraw.Draw(img)
        center = self.get_center()

        # 绘制螺旋形线条，形成漩涡效果（与起点不同风格）
        num_arms = 4
        num_turns = 3
        max_radius = self.size / 2 - 1

        for arm in range(num_arms):
            angle_offset = (arm * 360 / num_arms)

            for step in range(40):
                t1 = step / 40.0
                t2 = (step + 1) / 40.0

                r1 = t1 * max_radius
                r2 = t2 * max_radius

                angle1 = math.radians(angle_offset + t1 * 360 * num_turns)
                angle2 = math.radians(angle_offset + t2 * 360 * num_turns)

                x1 = center[0] + r1 * math.cos(angle1)
                y1 = center[1] + r1 * math.sin(angle1)
                x2 = center[0] + r2 * math.cos(angle2)
                y2 = center[1] + r2 * math.sin(angle2)

                draw.line([(x1, y1), (x2, y2)], fill=self.color, width=1)

        # 添加中心圆环
        center_radius = 4
        x1, y1 = center[0] - center_radius, center[1] - center_radius
        x2, y2 = center[0] + center_radius, center[1] + center_radius
        draw.ellipse([x1, y1, x2, y2], outline=self.color, width=1)

        return img


def create_tilemap(images, output_path, tile_size=48):
    """创建tilemap图集"""
    if not images:
        return
    
    num_tiles = len(images)
    cols = int(math.ceil(math.sqrt(num_tiles)))
    rows = int(math.ceil(num_tiles / cols))
    
    tilemap_width = cols * tile_size
    tilemap_height = rows * tile_size
    
    tilemap = Image.new('RGBA', (tilemap_width, tilemap_height), (0, 0, 0, 0))
    
    for idx, img in enumerate(images):
        col = idx % cols
        row = idx // cols
        x = col * tile_size
        y = row * tile_size
        tilemap.paste(img, (x, y))
    
    tilemap.save(output_path)
    print(f'Created tilemap: {output_path} ({cols}x{rows})')


def generate_all_tiles(output_dir='output', color=(255, 255, 255, 255)):
    os.makedirs(output_dir, exist_ok=True)
    
    gen = TileGenerator(48, color)
    all_tiles = []
    
    # ===== 48x48地图图形 =====
    # 只在最外层描边的正方形, 白色，作为基础网格素材
    map_grid = gen.draw_map_grid()
    map_grid.save(os.path.join(output_dir, '地图_基础网格.png'))
    all_tiles.append(map_grid)
    
    # 一张图中画三个大小不一的三角形, 白色，作为山体障碍物素材
    map_mountain = gen.draw_map_obstacle_mountain()
    map_mountain.save(os.path.join(output_dir, '地图_山体障碍物.png'))
    all_tiles.append(map_mountain)
    
    # 随机64个像素点的无描边正方形48x48像素，作为迷雾素材
    map_fog = gen.draw_map_fog(64)
    map_fog.save(os.path.join(output_dir, '地图_迷雾.png'))
    all_tiles.append(map_fog)

    # 起点传送门，漩涡效果
    map_portal_start = gen.draw_portal_start()
    map_portal_start.save(os.path.join(output_dir, '地图_起点传送门.png'))
    all_tiles.append(map_portal_start)

    # 终点传送门，漩涡效果
    map_portal_end = gen.draw_portal_end()
    map_portal_end.save(os.path.join(output_dir, '地图_终点传送门.png'))
    all_tiles.append(map_portal_end)

    # ===== 48x48精灵图形（只需要描边）=====
    # 圆形
    sprite_circle = gen.draw_circle_outline(margin=4)
    sprite_circle.save(os.path.join(output_dir, '精灵_圆形.png'))
    all_tiles.append(sprite_circle)
    
    # 三角形
    sprite_triangle = gen.draw_polygon_outline(3, margin=4)
    sprite_triangle.save(os.path.join(output_dir, '精灵_三角形.png'))
    all_tiles.append(sprite_triangle)
    
    # 正方形
    sprite_square = gen.draw_square_outline(margin=4)
    sprite_square.save(os.path.join(output_dir, '精灵_正方形.png'))
    all_tiles.append(sprite_square)
    
    # 五边形
    sprite_pentagon = gen.draw_polygon_outline(5, margin=4)
    sprite_pentagon.save(os.path.join(output_dir, '精灵_五边形.png'))
    all_tiles.append(sprite_pentagon)
    
    # 六边形
    sprite_hexagon = gen.draw_polygon_outline(6, margin=4)
    sprite_hexagon.save(os.path.join(output_dir, '精灵_六边形.png'))
    all_tiles.append(sprite_hexagon)
    
    # ===== 48x48怪物图形（全部填充）=====
    # 六边形
    monster_hexagon1 = gen.draw_polygon_fill(6, margin=4)
    monster_hexagon1.save(os.path.join(output_dir, '怪物_六边形_1.png'))
    all_tiles.append(monster_hexagon1)
    
    # 圆形
    monster_circle = gen.draw_circle_fill(margin=4)
    monster_circle.save(os.path.join(output_dir, '怪物_圆形.png'))
    all_tiles.append(monster_circle)
    
    # 三角形
    monster_triangle = gen.draw_polygon_fill(3, margin=4)
    monster_triangle.save(os.path.join(output_dir, '怪物_三角形.png'))
    all_tiles.append(monster_triangle)
    
    # 正方形
    monster_square = gen.draw_square_fill(margin=4)
    monster_square.save(os.path.join(output_dir, '怪物_正方形.png'))
    all_tiles.append(monster_square)
    
    # 五边形
    monster_pentagon = gen.draw_polygon_fill(5, margin=4)
    monster_pentagon.save(os.path.join(output_dir, '怪物_五边形.png'))
    all_tiles.append(monster_pentagon)
    
    # 六边形
    monster_hexagon2 = gen.draw_polygon_fill(6, margin=4)
    monster_hexagon2.save(os.path.join(output_dir, '怪物_六边形_2.png'))
    all_tiles.append(monster_hexagon2)
    
    # ===== 创建tilemap图集 =====
    create_tilemap(all_tiles, os.path.join(output_dir, 'tilemap.png'), tile_size=48)
    
    print(f'\nAll tiles and tilemaps generated successfully to {output_dir}!')


if __name__ == '__main__':
    generate_all_tiles()
