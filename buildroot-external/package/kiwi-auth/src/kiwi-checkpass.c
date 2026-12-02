/*
 * kiwi-checkpass - verify a password for the Kiwi OS login and lock screens.
 * SPDX-License-Identifier: MIT
 *
 * Usage: kiwi-checkpass [USER]  (the password is read from standard input)
 *
 * Exit status: 0 = correct, 1 = wrong password, 2 = error / not allowed.
 *
 * Installed setuid root so that it can read /etc/shadow. Rules:
 *  - a normal user may only check their own password;
 *  - members of the "kiwi-greeter" group (the login screen) may check
 *    any regular account (uid >= 1000);
 *  - after a wrong password the helper waits 2 seconds (rate limit).
 */
#include <crypt.h>
#include <grp.h>
#include <pwd.h>
#include <shadow.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define MAX_PW 512

static int in_group(const char *name)
{
	struct group *gr = getgrnam(name);
	gid_t groups[64];
	int n, i;

	if (!gr)
		return 0;
	if (getgid() == gr->gr_gid)
		return 1;
	n = getgroups(64, groups);
	for (i = 0; i < n; i++)
		if (groups[i] == gr->gr_gid)
			return 1;
	return 0;
}

static int equal(const char *a, const char *b)
{
	size_t la = strlen(a), lb = strlen(b), i;
	unsigned char diff = la != lb;

	for (i = 0; i < la && i < lb; i++)
		diff |= (unsigned char)a[i] ^ (unsigned char)b[i];
	return diff == 0;
}

int main(int argc, char **argv)
{
	struct passwd *caller = getpwuid(getuid());
	struct passwd *target;
	struct spwd *sp;
	char pw[MAX_PW + 2];
	const char *hash, *res;
	size_t len;
	int ok;

	if (!caller)
		return 2;
	if (argc > 1 && strcmp(argv[1], caller->pw_name) != 0) {
		if (!in_group("kiwi-greeter"))
			return 2;
		target = getpwnam(argv[1]);
		if (!target || target->pw_uid < 1000)
			return 2;
	} else {
		target = caller;
	}

	if (!fgets(pw, sizeof(pw), stdin))
		pw[0] = '\0';
	len = strlen(pw);
	if (len && pw[len - 1] == '\n')
		pw[--len] = '\0';

	sp = getspnam(target->pw_name);
	hash = sp ? sp->sp_pwdp : target->pw_passwd;
	if (!hash)
		return 2;

	if (hash[0] == '\0') {
		ok = (len == 0);
	} else if (hash[0] == '!' || hash[0] == '*') {
		ok = 0;
	} else {
		res = crypt(pw, hash);
		ok = res && equal(res, hash);
	}
	explicit_bzero(pw, sizeof(pw));

	if (!ok) {
		sleep(2);
		return 1;
	}
	return 0;
}
