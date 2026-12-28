import { isRole } from '@modules/identity/domain/Role';

it.each(['STUDENT', 'DRIVER', 'ADMIN', 'SUPPORT'])('reconoce el rol %s', role => {
    expect(isRole(role)).toBe(true);
});

it.each(['student', 'GUEST', null])('rechaza el rol desconocido %p', role => {
    expect(isRole(role)).toBe(false);
});
