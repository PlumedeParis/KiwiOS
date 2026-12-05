/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef LABWC_ANIMATION_H
#define LABWC_ANIMATION_H

struct view;

/* Kiwi OS window animations: call after a view is mapped / before it is unmapped */
void animation_view_mapped(struct view *view);
void animation_view_unmapping(struct view *view);

#endif /* LABWC_ANIMATION_H */
