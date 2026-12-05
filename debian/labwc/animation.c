// SPDX-License-Identifier: GPL-2.0-only
/*
 * Kiwi OS window animations for labwc.
 *
 *  - opening:    the window fades in
 *  - closing:    a copy of the window fades out and shrinks a little
 *  - minimizing: a copy shrinks into the window's Dock icon and fades
 *                (bottom centre of the screen if the Dock has no icon for it)
 *
 * The closing and minimizing copies reference the window's last buffers, so
 * the client can go away at once. Nothing runs for full-screen windows
 * (games) or when "Reduce motion" is chosen (KIWI_MOTION=reduced in
 * ~/.config/kiwi/appearance.conf).
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <wlr/types/wlr_output_layout.h>
#include <wlr/types/wlr_scene.h>
#include <wlr/util/box.h>
#include "animation.h"
#include "common/mem.h"
#include "labwc.h"
#include "view.h"

#ifndef OPEN_MS
#define OPEN_MS 170
#endif
#ifndef CLOSE_MS
#define CLOSE_MS 160
#endif
#ifndef MINIMIZE_MS
#define MINIMIZE_MS 240
#endif
#define TICK_MS 8

static uint32_t
now_ms(void)
{
	struct timespec ts;
	clock_gettime(CLOCK_MONOTONIC, &ts);
	return (uint32_t)(ts.tv_sec * 1000 + ts.tv_nsec / 1000000);
}

static float
ease_out(float t)
{
	float u = 1.0f - t;
	return 1.0f - u * u * u;
}

static float
ease_in_out(float t)
{
	return t < 0.5f ? 4.0f * t * t * t : 1.0f - powf(-2.0f * t + 2.0f, 3.0f) / 2.0f;
}

static bool
motion_reduced(void)
{
	char path[4096];
	const char *xdg = getenv("XDG_CONFIG_HOME");
	const char *home = getenv("HOME");
	if (xdg && *xdg) {
		snprintf(path, sizeof(path), "%s/kiwi/appearance.conf", xdg);
	} else if (home) {
		snprintf(path, sizeof(path), "%s/.config/kiwi/appearance.conf", home);
	} else {
		return false;
	}
	FILE *f = fopen(path, "r");
	if (!f) {
		return false;
	}
	char line[256];
	bool reduced = false;
	while (fgets(line, sizeof(line), f)) {
		if (!strncmp(line, "KIWI_MOTION=", 12)) {
			reduced = strstr(line + 12, "reduced") != NULL;
		}
	}
	fclose(f);
	return reduced;
}

static bool
wanted(struct view *view)
{
	return view && view->scene_tree && view->output && view->output->wlr_output
		&& !view->fullscreen && !motion_reduced();
}

/* ------------------------------------------------------------- opening */

struct rect_ref {
	struct wlr_scene_rect *rect;
	float color[4];
	struct wl_listener destroy;
	struct wl_list link;
};

struct opening {
	struct wlr_scene_tree *tree;
	struct wl_event_source *timer;
	uint32_t start;
	struct wl_list rects;          /* struct rect_ref */
	struct wl_listener destroy;    /* the window's tree went away */
	struct wl_list link;
};

static struct wl_list openings = { &openings, &openings };

static void
rect_ref_destroy(struct wl_listener *listener, void *data)
{
	struct rect_ref *ref = wl_container_of(listener, ref, destroy);
	wl_list_remove(&ref->destroy.link);
	wl_list_remove(&ref->link);
	free(ref);
}

static void
collect_rects(struct opening *o, struct wlr_scene_node *node)
{
	if (node->type == WLR_SCENE_NODE_RECT) {
		struct rect_ref *ref = znew(*ref);
		ref->rect = wlr_scene_rect_from_node(node);
		memcpy(ref->color, ref->rect->color, sizeof(ref->color));
		ref->destroy.notify = rect_ref_destroy;
		wl_signal_add(&node->events.destroy, &ref->destroy);
		wl_list_insert(&o->rects, &ref->link);
	} else if (node->type == WLR_SCENE_NODE_TREE) {
		struct wlr_scene_tree *tree = wlr_scene_tree_from_node(node);
		struct wlr_scene_node *child;
		wl_list_for_each(child, &tree->children, link) {
			collect_rects(o, child);
		}
	}
}

static void
set_buffers_alpha(struct wlr_scene_node *node, float alpha)
{
	if (node->type == WLR_SCENE_NODE_BUFFER) {
		wlr_scene_buffer_set_opacity(wlr_scene_buffer_from_node(node), alpha);
	} else if (node->type == WLR_SCENE_NODE_TREE) {
		struct wlr_scene_tree *tree = wlr_scene_tree_from_node(node);
		struct wlr_scene_node *child;
		wl_list_for_each(child, &tree->children, link) {
			set_buffers_alpha(child, alpha);
		}
	}
}

static void
opening_set_alpha(struct opening *o, float alpha)
{
	set_buffers_alpha(&o->tree->node, alpha);
	struct rect_ref *ref;
	wl_list_for_each(ref, &o->rects, link) {
		/* scene colours are premultiplied */
		float c[4] = { ref->color[0] * alpha, ref->color[1] * alpha,
			ref->color[2] * alpha, ref->color[3] * alpha };
		wlr_scene_rect_set_color(ref->rect, c);
	}
}

static void
opening_free(struct opening *o, bool restore)
{
	if (restore) {
		opening_set_alpha(o, 1.0f);
	}
	struct rect_ref *ref, *tmp;
	wl_list_for_each_safe(ref, tmp, &o->rects, link) {
		wl_list_remove(&ref->destroy.link);
		wl_list_remove(&ref->link);
		free(ref);
	}
	wl_event_source_remove(o->timer);
	wl_list_remove(&o->destroy.link);
	wl_list_remove(&o->link);
	free(o);
}

static void
opening_tree_destroy(struct wl_listener *listener, void *data)
{
	struct opening *o = wl_container_of(listener, o, destroy);
	opening_free(o, /* restore */ false);
}

static int
opening_tick(void *data)
{
	struct opening *o = data;
	float t = (float)(now_ms() - o->start) / OPEN_MS;
	if (t >= 1.0f) {
		opening_free(o, /* restore */ true);
		return 0;
	}
	opening_set_alpha(o, ease_out(t));
	wl_event_source_timer_update(o->timer, TICK_MS);
	return 0;
}

static struct opening *
opening_find(struct wlr_scene_tree *tree)
{
	struct opening *o;
	wl_list_for_each(o, &openings, link) {
		if (o->tree == tree) {
			return o;
		}
	}
	return NULL;
}

void
animation_view_mapped(struct view *view)
{
	if (!wanted(view)) {
		return;
	}
	struct opening *old = opening_find(view->scene_tree);
	if (old) {
		opening_free(old, /* restore */ true);
	}
	struct opening *o = znew(*o);
	o->tree = view->scene_tree;
	o->start = now_ms();
	wl_list_init(&o->rects);
	collect_rects(o, &o->tree->node);
	o->destroy.notify = opening_tree_destroy;
	wl_signal_add(&o->tree->node.events.destroy, &o->destroy);
	o->timer = wl_event_loop_add_timer(view->server->wl_event_loop, opening_tick, o);
	wl_list_insert(&openings, &o->link);
	opening_set_alpha(o, 0.0f);
	wl_event_source_timer_update(o->timer, TICK_MS);
}

/* ------------------------------------------------- closing, minimizing */

struct item {
	struct wlr_scene_node *node;
	int x, y, w, h;                /* relative to the copy's origin */
	float opacity;                 /* buffers */
	float color[4];                /* rects */
	struct wl_list link;
};

struct closing {
	struct wlr_scene_tree *tree;
	struct wl_event_source *timer;
	uint32_t start, duration;
	bool minimize;
	float cx, cy;                  /* centre of the window */
	float tx, ty;                  /* minimize: where the centre goes */
	float s_end;                   /* minimize: final scale (about the size of a Dock icon) */
	struct wl_list items;
	/* the window's content: wlroots hides it (and the trees inside it) just
	 * before labwc hears that a client closed its window, but its last
	 * buffers are still there; hidden parts without a buffer are skipped */
	struct wlr_scene_node *content;
};

static struct wlr_scene_tree *anim_tree;   /* above windows, below the top bar and the Dock */

static void
copy_node(struct closing *c, struct wlr_scene_node *node, int ox, int oy, bool in_content)
{
	in_content = in_content || node == c->content;
	if (!node->enabled && !in_content) {
		return;
	}
	int x = ox + node->x, y = oy + node->y;
	if (node->type == WLR_SCENE_NODE_TREE) {
		struct wlr_scene_tree *tree = wlr_scene_tree_from_node(node);
		struct wlr_scene_node *child;
		wl_list_for_each(child, &tree->children, link) {
			copy_node(c, child, x, y, in_content);
		}
		return;
	}
	struct item *it = znew(*it);
	it->x = x;
	it->y = y;
	if (node->type == WLR_SCENE_NODE_RECT) {
		struct wlr_scene_rect *r = wlr_scene_rect_from_node(node);
		it->w = r->width;
		it->h = r->height;
		memcpy(it->color, r->color, sizeof(it->color));
		it->node = &wlr_scene_rect_create(c->tree, r->width, r->height, r->color)->node;
	} else {
		struct wlr_scene_buffer *b = wlr_scene_buffer_from_node(node);
		if (!b->buffer) {
			free(it);
			return;
		}
		it->w = b->dst_width > 0 ? b->dst_width : b->buffer_width;
		it->h = b->dst_height > 0 ? b->dst_height : b->buffer_height;
		it->opacity = b->opacity;
		struct wlr_scene_buffer *nb = wlr_scene_buffer_create(c->tree, b->buffer);
		if (!nb) {
			free(it);
			return;
		}
		if (!wlr_fbox_empty(&b->src_box)) {
			wlr_scene_buffer_set_source_box(nb, &b->src_box);
		}
		wlr_scene_buffer_set_transform(nb, b->transform);
		wlr_scene_buffer_set_filter_mode(nb, WLR_SCALE_FILTER_BILINEAR);
		wlr_scene_buffer_set_opacity(nb, b->opacity);
		it->node = &nb->node;
	}
	if (it->w <= 0 || it->h <= 0) {
		wlr_scene_node_destroy(it->node);
		free(it);
		return;
	}
	wlr_scene_node_set_position(it->node, x, y);
	wl_list_insert(c->items.prev, &it->link);   /* keep the stacking order */
}

static void
closing_free(struct closing *c)
{
	struct item *it, *tmp;
	wl_list_for_each_safe(it, tmp, &c->items, link) {
		wl_list_remove(&it->link);
		free(it);
	}
	wlr_scene_node_destroy(&c->tree->node);    /* releases the buffers */
	wl_event_source_remove(c->timer);
	free(c);
}

static int
closing_tick(void *data)
{
	struct closing *c = data;
	float t = (float)(now_ms() - c->start) / c->duration;
	if (t >= 1.0f) {
		closing_free(c);
		return 0;
	}
	float s, alpha, mx = c->cx, my = c->cy;
	if (c->minimize) {
		float e = ease_in_out(t);
		s = 1.0f - (1.0f - c->s_end) * e;
		alpha = 1.0f - e * e;
		mx = c->cx + (c->tx - c->cx) * e;
		my = c->cy + (c->ty - c->cy) * e;
	} else {
		float e = ease_out(t);
		s = 1.0f - 0.08f * e;
		alpha = 1.0f - e;
	}
	struct item *it;
	wl_list_for_each(it, &c->items, link) {
		int x = (int)lroundf(mx + (it->x - c->cx) * s);
		int y = (int)lroundf(my + (it->y - c->cy) * s);
		int w = (int)fmaxf(1.0f, lroundf(it->w * s));
		int h = (int)fmaxf(1.0f, lroundf(it->h * s));
		wlr_scene_node_set_position(it->node, x, y);
		if (it->node->type == WLR_SCENE_NODE_RECT) {
			struct wlr_scene_rect *r = wlr_scene_rect_from_node(it->node);
			float col[4] = { it->color[0] * alpha, it->color[1] * alpha,
				it->color[2] * alpha, it->color[3] * alpha };
			wlr_scene_rect_set_size(r, w, h);
			wlr_scene_rect_set_color(r, col);
		} else {
			struct wlr_scene_buffer *b = wlr_scene_buffer_from_node(it->node);
			wlr_scene_buffer_set_dest_size(b, w, h);
			wlr_scene_buffer_set_opacity(b, it->opacity * alpha);
		}
	}
	wl_event_source_timer_update(c->timer, TICK_MS);
	return 0;
}

/* The Kiwi Dock writes where each running window's icon is ($XDG_RUNTIME_DIR/kiwi-dock-icons,
 * one line per window: app_id <tab> x <tab> y, in layout coordinates). */
static bool
dock_icon(struct view *view, float *x, float *y)
{
	const char *app_id = view_get_string_prop(view, "app_id");
	const char *dir = getenv("XDG_RUNTIME_DIR");
	if (!app_id || !*app_id || !dir) {
		return false;
	}
	char path[4096];
	snprintf(path, sizeof(path), "%s/kiwi-dock-icons", dir);
	FILE *f = fopen(path, "r");
	if (!f) {
		return false;
	}
	char line[512];
	bool found = false;
	while (!found && fgets(line, sizeof(line), f)) {
		char *tab = strchr(line, '\t');
		int ix, iy;
		if (!tab) {
			continue;
		}
		*tab = '\0';
		if (!strcmp(line, app_id) && sscanf(tab + 1, "%d %d", &ix, &iy) == 2) {
			*x = ix;
			*y = iy;
			found = true;
		}
	}
	fclose(f);
	return found;
}

void
animation_view_unmapping(struct view *view)
{
	if (!wanted(view) || !view->scene_tree->node.enabled) {
		return;
	}
	struct server *server = view->server;
	if (!anim_tree) {
		anim_tree = wlr_scene_tree_create(&server->scene->tree);
		wlr_scene_node_place_above(&anim_tree->node,
			&server->view_tree_always_on_top->node);
	}
	int lx, ly;
	if (!wlr_scene_node_coords(&view->scene_tree->node, &lx, &ly)) {
		return;
	}
	struct closing *c = znew(*c);
	c->tree = wlr_scene_tree_create(anim_tree);
	wl_list_init(&c->items);
	c->content = view->content_tree ? &view->content_tree->node : NULL;
	copy_node(c, &view->scene_tree->node, lx - view->scene_tree->node.x,
		ly - view->scene_tree->node.y, false);
	if (wl_list_empty(&c->items)) {
		wlr_scene_node_destroy(&c->tree->node);
		free(c);
		return;
	}
	c->minimize = view->minimized;
	c->duration = c->minimize ? MINIMIZE_MS : CLOSE_MS;
	c->cx = view->current.x + view->current.width / 2.0f;
	c->cy = view->current.y + view->current.height / 2.0f;
	if (c->minimize && !dock_icon(view, &c->tx, &c->ty)) {
		struct wlr_box ob;
		wlr_output_layout_get_box(server->output_layout, view->output->wlr_output, &ob);
		c->tx = ob.x + ob.width / 2.0f;
		c->ty = ob.y + ob.height - 36.0f;
	}
	float big = fmaxf(view->current.width, view->current.height);
	c->s_end = big > 56.0f ? 56.0f / big : 1.0f;
	c->start = now_ms();
	c->timer = wl_event_loop_add_timer(server->wl_event_loop, closing_tick, c);
	wl_event_source_timer_update(c->timer, 1);
}
